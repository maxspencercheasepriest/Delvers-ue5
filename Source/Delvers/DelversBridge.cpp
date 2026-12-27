#include "DelversBridge.h"

#include "CollisionQueryParams.h"
#include "Components/PrimitiveComponent.h"
#include "Containers/Ticker.h"
#include "Core/PyGlue.h"
#include "Engine/Engine.h"
#include "Engine/HitResult.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/PlatformProcess.h"
#include "Misc/MessageDialog.h"
#include "Misc/Paths.h"
#include "UObject/ObjectKey.h"
#include "UObject/UnrealType.h"
#include "UObject/WeakObjectPtr.h"

DEFINE_LOG_CATEGORY_STATIC(LogDelvers, Log, All);

namespace DelversBridge
{
using Delve::FAny;
using FKind = Delve::FAny::EKind;

// ---- things in Unreal, by number. To Python one is the text "\1" and its number
constexpr char Mark = '\1';
TArray<TWeakObjectPtr<UObject>> Known;
TMap<FObjectKey, int32> Numbers;

FString Wide(const std::string& Text)
{
	return FString(UTF8_TO_TCHAR(Text.c_str()));
}

std::string Narrow(const FString& Text)
{
	return std::string(TCHAR_TO_UTF8(*Text));
}

FAny Give(UObject* Object)
{
	if (!IsValid(Object))
	{
		return FAny();
	}
	int32 Number = 0;
	if (const int32* Before = Numbers.Find(FObjectKey(Object)))
	{
		Number = *Before;
	}
	else
	{
		Number = Known.Add(TWeakObjectPtr<UObject>(Object));
		Numbers.Add(FObjectKey(Object), Number);
		if (!Object->IsA<UWorld>() && !Object->GetTypedOuter<UWorld>())
		{
			Object->AddToRoot(); // a picture, sound or material: nothing in Unreal may know that Python is still using it
		}
	}
	return FAny::OfText(std::string(1, Mark) + std::to_string(Number));
}

UObject* Take(const FAny& From)
{
	if (From.Kind != FKind::Text || From.Text.size() < 2 || From.Text[0] != Mark)
	{
		return nullptr;
	}
	const int32 Number = FCString::Atoi(*Wide(From.Text.substr(1)));
	return Known.IsValidIndex(Number) ? Known[Number].Get() : nullptr;
}

// ---- values
FAny Read(const FProperty* Property, const void* At)
{
	if (const FBoolProperty* Bool = CastField<FBoolProperty>(Property))
	{
		return FAny::OfBool(Bool->GetPropertyValue(At));
	}
	if (const FEnumProperty* Enum = CastField<FEnumProperty>(Property))
	{
		return FAny::OfInt(Enum->GetUnderlyingProperty()->GetSignedIntPropertyValue(At));
	}
	if (const FNumericProperty* Number = CastField<FNumericProperty>(Property))
	{
		return Number->IsFloatingPoint() ? FAny::OfReal(Number->GetFloatingPointPropertyValue(At)) : FAny::OfInt(Number->GetSignedIntPropertyValue(At));
	}
	if (const FNameProperty* Name = CastField<FNameProperty>(Property))
	{
		return FAny::OfText(Narrow(Name->GetPropertyValue(At).ToString()));
	}
	if (const FStrProperty* Text = CastField<FStrProperty>(Property))
	{
		return FAny::OfText(Narrow(Text->GetPropertyValue(At)));
	}
	if (const FObjectPropertyBase* Object = CastField<FObjectPropertyBase>(Property))
	{
		return Give(Object->GetObjectPropertyValue(At));
	}
	if (const FArrayProperty* Array = CastField<FArrayProperty>(Property))
	{
		FAny Out = FAny::OfList();
		FScriptArrayHelper Items(Array, At);
		for (int32 i = 0; i < Items.Num(); ++i)
		{
			Out.List.push_back(Read(Array->Inner, Items.GetRawPtr(i)));
		}
		return Out;
	}
	if (const FStructProperty* Struct = CastField<FStructProperty>(Property))
	{
		FAny Out = FAny::OfList();
		const UScriptStruct* Shape = Struct->Struct;
		if (Shape != FHitResult::StaticStruct()) // big, and nobody looks at the ones that come back from moving things
		{
			for (TFieldIterator<FProperty> It(Shape); It; ++It)
			{
				Out.List.push_back(Read(*It, It->ContainerPtrToValuePtr<void>(At)));
			}
		}
		return Out;
	}
	return FAny();
}

bool Write(const FProperty* Property, void* At, const FAny& Value, std::string& Why)
{
	const auto Wrong = [&]()
	{
		Why = "the wrong kind of value for " + Narrow(Property->GetName());
		return false;
	};
	if (const FBoolProperty* Bool = CastField<FBoolProperty>(Property))
	{
		if (!Value.IsNumber())
		{
			return Wrong();
		}
		Bool->SetPropertyValue(At, Value.AsReal() != 0.);
		return true;
	}
	if (const FEnumProperty* Enum = CastField<FEnumProperty>(Property))
	{
		if (!Value.IsNumber())
		{
			return Wrong();
		}
		Enum->GetUnderlyingProperty()->SetIntPropertyValue(At, static_cast<int64>(Value.AsInt()));
		return true;
	}
	if (const FNumericProperty* Number = CastField<FNumericProperty>(Property))
	{
		if (!Value.IsNumber())
		{
			return Wrong();
		}
		if (Number->IsFloatingPoint())
		{
			Number->SetFloatingPointPropertyValue(At, Value.AsReal());
		}
		else
		{
			Number->SetIntPropertyValue(At, static_cast<int64>(Value.AsInt()));
		}
		return true;
	}
	if (const FNameProperty* Name = CastField<FNameProperty>(Property))
	{
		if (Value.Kind != FKind::Text)
		{
			return Wrong();
		}
		Name->SetPropertyValue(At, FName(*Wide(Value.Text)));
		return true;
	}
	if (const FStrProperty* Text = CastField<FStrProperty>(Property))
	{
		if (Value.Kind != FKind::Text)
		{
			return Wrong();
		}
		Text->SetPropertyValue(At, Wide(Value.Text));
		return true;
	}
	if (const FObjectPropertyBase* Object = CastField<FObjectPropertyBase>(Property))
	{
		UObject* Thing = Take(Value);
		const UClass* Class = Object->PropertyClass;
		if ((!Thing && Value.Kind != FKind::None) || (Thing && Class && !Thing->IsA(Class)))
		{
			return Wrong();
		}
		Object->SetObjectPropertyValue(At, Thing);
		return true;
	}
	if (const FStructProperty* Struct = CastField<FStructProperty>(Property))
	{
		size_t i = 0;
		const UScriptStruct* Shape = Struct->Struct;
		if (Value.Kind != FKind::List)
		{
			return Wrong();
		}
		for (TFieldIterator<FProperty> It(Shape); It && i < Value.List.size(); ++It, ++i)
		{
			if (!Write(*It, It->ContainerPtrToValuePtr<void>(At), Value.List[i], Why))
			{
				return false;
			}
		}
		return true;
	}
	return Wrong();
}

// ---- properties, by the names Python uses for them: base_eye_height is BaseEyeHeight, visible is bVisible
FString Plain(const FString& Name)
{
	return Name.Replace(TEXT("_"), TEXT("")).ToLower();
}

const FProperty* Named(const UStruct* In, const FString& Name)
{
	static TMap<FString, const FProperty*> Found;
	const FString Key = In->GetPathName() + TEXT(":") + Name;
	if (const FProperty* const* Before = Found.Find(Key))
	{
		return *Before;
	}
	const FString Want = Plain(Name);
	const FProperty* Best = nullptr;
	for (TFieldIterator<FProperty> It(In); It && !Best; ++It)
	{
		const FString Has = Plain(It->GetName());
		if (Has == Want || Has == TEXT("b") + Want)
		{
			Best = *It;
		}
	}
	if (Best)
	{
		Found.Add(Key, Best);
	}
	return Best;
}

/** settings.auto_exposure_bias goes into the struct. Gives back the property and where its value is. */
const FProperty* Reach(UObject* Object, const std::string& Path, void*& At, std::string& Why)
{
	TArray<FString> Parts;
	Wide(Path).ParseIntoArray(Parts, TEXT("."));
	const UStruct* In = Object->GetClass();
	void* Holder = Object;
	const FProperty* Property = nullptr;
	for (int32 i = 0; i < Parts.Num(); ++i)
	{
		Property = In ? Named(In, Parts[i]) : nullptr;
		if (!Property)
		{
			Why = "no property " + Path + " on " + Narrow(Object->GetClass()->GetName());
			return nullptr;
		}
		At = Property->ContainerPtrToValuePtr<void>(Holder);
		Holder = At;
		const FStructProperty* Struct = CastField<FStructProperty>(Property);
		In = nullptr;
		if (Struct)
		{
			const UScriptStruct* Shape = Struct->Struct;
			In = Shape;
		}
	}
	return Property;
}

// ---- functions
bool IsInput(const FProperty* Property)
{
	return !Property->HasAnyPropertyFlags(CPF_ReturnParm) && (!Property->HasAnyPropertyFlags(CPF_OutParm) || Property->HasAnyPropertyFlags(CPF_ReferenceParm));
}

bool CallFunction(UObject* Object, const std::string& Name, const std::vector<FAny>& With, size_t First, FAny& Out, std::string& Why)
{
	UFunction* Function = Object->FindFunction(FName(*Wide(Name)));
	if (!Function)
	{
		Why = "no function " + Name + " on " + Narrow(Object->GetClass()->GetName());
		return false;
	}
	uint8* Frame = static_cast<uint8*>(FMemory::Malloc(FMath::Max<int32>(1, Function->ParmsSize), 16));
	FMemory::Memzero(Frame, FMath::Max<int32>(1, Function->ParmsSize));
	for (TFieldIterator<FProperty> It(Function); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
	{
		It->InitializeValue_InContainer(Frame);
	}
	bool bGood = true;
	size_t Next = First;
	for (TFieldIterator<FProperty> It(Function); It && bGood && It->HasAnyPropertyFlags(CPF_Parm); ++It)
	{
		if (IsInput(*It) && Next < With.size())
		{
			bGood = Write(*It, It->ContainerPtrToValuePtr<void>(Frame), With[Next++], Why);
		}
	}
	if (bGood && Next < With.size())
	{
		Why = "too many values for " + Name;
		bGood = false;
	}
	if (bGood)
	{
		Object->ProcessEvent(Function, Frame);
		Out = FAny::OfList(); // what it returns first, then whatever else it fills in
		if (const FProperty* Return = Function->GetReturnProperty())
		{
			Out.List.push_back(Read(Return, Return->ContainerPtrToValuePtr<void>(Frame)));
		}
		for (TFieldIterator<FProperty> It(Function); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
		{
			if (!IsInput(*It) && !It->HasAnyPropertyFlags(CPF_ReturnParm))
			{
				Out.List.push_back(Read(*It, It->ContainerPtrToValuePtr<void>(Frame)));
			}
		}
	}
	for (TFieldIterator<FProperty> It(Function); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
	{
		It->DestroyValue_InContainer(Frame);
	}
	FMemory::Free(Frame);
	return bGood;
}

UWorld* GameWorld()
{
	if (GEngine)
	{
		for (const FWorldContext& Context : GEngine->GetWorldContexts())
		{
			if (Context.WorldType == EWorldType::Game && Context.World())
			{
				return Context.World();
			}
		}
	}
	return nullptr;
}

/** What is in the way between two places, exactly, triangle by triangle. */
FAny Trace(UWorld* World, const std::vector<FAny>& With)
{
	const FVector From(With[1].AsReal(), With[2].AsReal(), With[3].AsReal());
	const FVector To(With[4].AsReal(), With[5].AsReal(), With[6].AsReal());
	FCollisionQueryParams Params(FName(TEXT("Delvers")), true);
	Params.bReturnFaceIndex = true;
	for (size_t i = 7; i < With.size(); ++i)
	{
		if (const AActor* Not = Cast<AActor>(Take(With[i])))
		{
			Params.AddIgnoredActor(Not);
		}
	}
	FHitResult Hit;
	if (!World->LineTraceSingleByChannel(Hit, From, To, ECC_Visibility, Params))
	{
		return FAny();
	}
	FAny Out = FAny::OfList();
	for (const double Number : {double(Hit.Distance), double(Hit.ImpactPoint.X), double(Hit.ImpactPoint.Y), double(Hit.ImpactPoint.Z), double(Hit.ImpactNormal.X), double(Hit.ImpactNormal.Y), double(Hit.ImpactNormal.Z)})
	{
		Out.List.push_back(FAny::OfReal(Number));
	}
	Out.List.push_back(Give(Hit.GetActor()));
	Out.List.push_back(Give(Hit.GetComponent()));
	Out.List.push_back(FAny::OfInt(Hit.FaceIndex));
	Out.List.push_back(FAny::OfBool(Hit.bStartPenetrating != 0));
	return Out;
}

/** The one door between the two languages. */
bool Do(const std::string& What, const std::vector<FAny>& With, FAny& Out, std::string& Why)
{
	const auto Text = [&](size_t i) { return i < With.size() && With[i].Kind == FKind::Text ? With[i].Text : std::string(); };
	if (What == "world")
	{
		Out = Give(GameWorld());
		return true;
	}
	if (What == "root")
	{
		Out = FAny::OfText(Narrow(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir())));
		return true;
	}
	if (What == "log")
	{
		UE_LOG(LogDelvers, Warning, TEXT("%s"), *Wide(Text(0)));
		return true;
	}
	if (What == "find") // something by its path, brought in if it has to be. Nothing if there is no such thing
	{
		const FString Path = Wide(Text(0));
		UObject* Object = FindObject<UObject>(nullptr, *Path);
		Out = Give(Object ? Object : LoadObject<UObject>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet));
		return true;
	}

	UObject* Object = With.empty() ? nullptr : Take(With[0]);
	if (What == "valid")
	{
		Out = FAny::OfBool(Object != nullptr);
		return true;
	}
	if (!Object)
	{
		Why = "that thing is gone (" + Text(1) + ")";
		return false;
	}
	if (What == "call")
	{
		return CallFunction(Object, Text(1), With, 2, Out, Why);
	}
	if (What == "trace")
	{
		UWorld* World = Cast<UWorld>(Object);
		if (!World || With.size() < 7)
		{
			Why = "it needs a world and two places";
			return false;
		}
		Out = Trace(World, With);
		return true;
	}
	if (What == "get" || What == "set")
	{
		void* At = nullptr;
		const FProperty* Property = Reach(Object, Text(1), At, Why);
		if (!Property)
		{
			return false;
		}
		if (What == "get")
		{
			Out = Read(Property, At);
			return true;
		}
		if (With.size() < 3)
		{
			Why = "nothing to set it to";
			return false;
		}
		return Write(Property, At, With[2], Why);
	}
	if (What == "name")
	{
		Out = FAny::OfText(Narrow(Object->GetName()));
		return true;
	}
	if (What == "path")
	{
		Out = FAny::OfText(Narrow(Object->GetPathName()));
		return true;
	}
	if (What == "class")
	{
		Out = Give(Object->GetClass());
		return true;
	}
	if (What == "isa")
	{
		const UClass* Class = With.size() > 1 ? Cast<UClass>(Take(With[1])) : nullptr;
		Out = FAny::OfBool(Class && Object->IsA(Class));
		return true;
	}
	if (What == "takes") // how many values a function wants, or -1 if this kind of thing hasn't got it. Object is the class
	{
		const UClass* Class = Cast<UClass>(Object);
		const UFunction* Function = Class ? Class->FindFunctionByName(FName(*Wide(Text(1)))) : nullptr;
		int64 Many = Function ? 0 : -1;
		if (Function)
		{
			for (TFieldIterator<FProperty> It(Function); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			{
				Many += IsInput(*It) ? 1 : 0;
			}
		}
		Out = FAny::OfInt(Many);
		return true;
	}
	Why = "nobody here knows how";
	return false;
}

// ---- starting it, and every frame
void* Library = nullptr;
FTSTicker::FDelegateHandle Ticking;
bool bTried = false;
bool bRunning = false;

void* FindSymbol(const char* Symbol)
{
	return FPlatformProcess::GetDllExport(Library, ANSI_TO_TCHAR(Symbol));
}

void Fail(const FString& Why)
{
	UE_LOG(LogDelvers, Error, TEXT("%s"), *Why);
	FMessageDialog::Open(EAppMsgType::Ok, FText::FromString(TEXT("Delvers could not start. Send Claude a photo of this.\n\n") + Why));
}

void StartPython()
{
#if PLATFORM_WINDOWS
	const FString Root = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir());
	const FString Home = Root + TEXT("ThirdParty/Python/Win64/");
	Library = FPlatformProcess::GetDllHandle(*(Home + TEXT("python312.dll")));
	if (!Library)
	{
		Fail(TEXT("This file could not be opened: ") + Home + TEXT("python312.dll"));
		return;
	}
	const FString Path = Home + TEXT("python312.zip;") + Root + TEXT("Content/Game;") + Root + TEXT("Content/Python");
	const std::string Wrong = Delve::FPyGlue::Start(&FindSymbol, *Path, &Do);
	if (!Wrong.empty())
	{
		Fail(Wide(Wrong));
		return;
	}
	bRunning = Delve::FPyGlue::Run("import start") && Delve::FPyGlue::Hold("start", "tick");
	if (!bRunning)
	{
		Fail(TEXT("The game's own code did not start. The reason is in ") + Root + TEXT("Saved/LanternRow-error.txt"));
	}
#endif
}

bool Tick(float DeltaTime)
{
	if (GIsEditor || IsRunningCommandlet())
	{
		return false; // the editor has Python of its own
	}
	if (!bTried && GameWorld())
	{
		bTried = true;
		StartPython();
	}
	if (bRunning)
	{
		bRunning = Delve::FPyGlue::Call(DeltaTime);
	}
	return true;
}

void Startup()
{
	Ticking = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick), 0.f);
}

void Shutdown()
{
	bRunning = false;
	FTSTicker::GetCoreTicker().RemoveTicker(Ticking);
}
}
