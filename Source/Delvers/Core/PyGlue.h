#pragma once
// Runs the game's own Python (Content/Python) outside the editor. Plain C++, no Unreal and no Python headers, so Scripts/test_cpp.py can run it for real.
// Python is loaded while the game runs. Everything it wants done goes through one function, _delvers.do(what, ...), to whoever called Start.
#include <cstddef>
#include <cstdint>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

namespace Delve
{
/** Anything that can go between the two: nothing, yes or no, a whole number, a number, words, or a list of these. */
struct FAny
{
	enum class EKind : unsigned char { None, Bool, Int, Real, Text, List };
	EKind Kind = EKind::None;
	int64_t Whole = 0; // yes or no as well
	double Real = 0;
	std::string Text;
	std::vector<FAny> List;

	FAny() = default;
	static FAny OfBool(bool b) { FAny A; A.Kind = EKind::Bool; A.Whole = b ? 1 : 0; return A; }
	static FAny OfInt(int64_t i) { FAny A; A.Kind = EKind::Int; A.Whole = i; return A; }
	static FAny OfReal(double r) { FAny A; A.Kind = EKind::Real; A.Real = r; return A; }
	static FAny OfText(std::string t) { FAny A; A.Kind = EKind::Text; A.Text = std::move(t); return A; }
	static FAny OfList() { FAny A; A.Kind = EKind::List; return A; }

	bool IsNumber() const { return Kind == EKind::Bool || Kind == EKind::Int || Kind == EKind::Real; }
	double AsReal() const { return Kind == EKind::Real ? Real : static_cast<double>(Whole); }
	int64_t AsInt() const { return Kind == EKind::Real ? static_cast<int64_t>(Real) : Whole; }
};

class FPyGlue
{
public:
	/** Does one thing. Returns false, with why, if it couldn't. */
	using FDo = bool (*)(const std::string& What, const std::vector<FAny>& With, FAny& Out, std::string& Why);
	using FFind = void* (*)(const char* Symbol);

	/** Find gives the address of anything in the Python library. Path is where Python looks for its modules. Returns what went wrong, or nothing. */
	static std::string Start(FFind Find, const wchar_t* Path, FDo Doer)
	{
		FPyGlue& G = Get();
		std::string Missing;
		auto Need = [&](auto& Pointer, const char* Name)
		{
			void* Found = Find(Name);
			if (!Found)
			{
				Missing += std::string(" ") + Name;
			}
			Pointer = reinterpret_cast<std::decay_t<decltype(Pointer)>>(Found);
		};
		Need(G.SetPath, "Py_SetPath");
		Need(G.Initialize, "Py_InitializeEx");
		Need(G.RunString, "PyRun_SimpleString");
		Need(G.AddModule, "PyImport_AddModule");
		Need(G.NewFunction, "PyCFunction_NewEx");
		Need(G.SetAttr, "PyObject_SetAttrString");
		Need(G.GetAttr, "PyObject_GetAttrString");
		Need(G.CallObject, "PyObject_CallObject");
		Need(G.NewTuple, "PyTuple_New");
		Need(G.TupleSet, "PyTuple_SetItem");
		Need(G.SeqSize, "PySequence_Size");
		Need(G.SeqItem, "PySequence_GetItem");
		Need(G.FromReal, "PyFloat_FromDouble");
		Need(G.ToReal, "PyFloat_AsDouble");
		Need(G.FromInt, "PyLong_FromLongLong");
		Need(G.ToInt, "PyLong_AsLongLong");
		Need(G.FromBool, "PyBool_FromLong");
		Need(G.FromText, "PyUnicode_DecodeUTF8");
		Need(G.ToText, "PyUnicode_AsUTF8");
		Need(G.IsA, "PyObject_IsInstance");
		Need(G.SetError, "PyErr_SetString");
		Need(G.ClearError, "PyErr_Clear");
		Need(G.HasError, "PyErr_Occurred");
		Need(G.IncRef, "Py_IncRef");
		Need(G.DecRef, "Py_DecRef");
		Need(G.None, "_Py_NoneStruct");
		Need(G.BoolType, "PyBool_Type");
		Need(G.IntType, "PyLong_Type");
		Need(G.RealType, "PyFloat_Type");
		Need(G.TextType, "PyUnicode_Type");
		int *NoEnvironment = nullptr, *NoSite = nullptr, *NoUserSite = nullptr, *NoBytecode = nullptr;
		FObj** RuntimeError = nullptr;
		Need(NoEnvironment, "Py_IgnoreEnvironmentFlag");
		Need(NoSite, "Py_NoSiteFlag");
		Need(NoUserSite, "Py_NoUserSiteDirectory");
		Need(NoBytecode, "Py_DontWriteBytecodeFlag");
		Need(RuntimeError, "PyExc_RuntimeError");
		if (!Missing.empty())
		{
			return "Python is not the one expected. Missing:" + Missing;
		}
		*NoEnvironment = *NoSite = *NoUserSite = *NoBytecode = 1; // only the Python that came with the game, whatever else is installed
		G.Do = Doer;
		G.SetPath(Path);
		G.Initialize(0);
		G.Error = *RuntimeError;
		FObj* Module = G.AddModule("_delvers"); // (borrowed)
		static FMethod Method = {"do", &FPyGlue::Called, 1 /* METH_VARARGS */, nullptr};
		FObj* Function = Module ? G.NewFunction(&Method, nullptr, nullptr) : nullptr;
		if (!Function || G.SetAttr(Module, "do", Function) != 0)
		{
			return "Python started but would not take our function.";
		}
		G.DecRef(Function);
		G.bReady = true;
		return "";
	}

	/** Runs some Python. False if it stopped with an error, which the Python side is expected to have reported. */
	static bool Run(const char* Code) { return Get().bReady && Get().RunString(Code) == 0; }

	/** Fetches a function so that it can be called every frame: Call(dt). */
	static bool Hold(const char* Module, const char* Function)
	{
		FPyGlue& G = Get();
		FObj* M = G.bReady ? G.AddModule(Module) : nullptr;
		G.Every = M ? G.GetAttr(M, Function) : nullptr;
		if (!G.Every && G.bReady)
		{
			G.ClearError();
		}
		return G.Every != nullptr;
	}

	static bool Call(double Dt)
	{
		FPyGlue& G = Get();
		if (!G.Every)
		{
			return false;
		}
		FObj* Args = G.NewTuple(1);
		G.TupleSet(Args, 0, G.FromReal(Dt)); // (takes it over)
		FObj* Out = G.CallObject(G.Every, Args);
		G.DecRef(Args);
		if (!Out)
		{
			G.ClearError();
			return false;
		}
		G.DecRef(Out);
		return true;
	}

private:
	struct FObj;
	struct FMethod { const char* Name; FObj* (*Function)(FObj*, FObj*); int Flags; const char* Doc; };
	using FSize = std::ptrdiff_t;

	static FPyGlue& Get() { static FPyGlue G; return G; }

	static FObj* Called(FObj*, FObj* Args)
	{
		FPyGlue& G = Get();
		FAny All;
		std::string Why;
		if (!G.Take(Args, All, 0) || All.List.empty() || All.List[0].Kind != FAny::EKind::Text)
		{
			G.ClearError();
			G.SetError(G.Error, "Only plain values can be handed over.");
			return nullptr;
		}
		const std::string What = All.List[0].Text;
		All.List.erase(All.List.begin());
		FAny Out;
		if (!G.Do(What, All.List, Out, Why))
		{
			G.SetError(G.Error, (What + ": " + Why).c_str());
			return nullptr;
		}
		return G.Give(Out);
	}

	bool Take(FObj* From, FAny& To, int Deep)
	{
		if (From == None)
		{
			return true;
		}
		if (IsA(From, BoolType) == 1 || IsA(From, IntType) == 1)
		{
			To.Kind = IsA(From, BoolType) == 1 ? FAny::EKind::Bool : FAny::EKind::Int;
			To.Whole = ToInt(From);
			return To.Whole != -1 || !HasError(); // (a number too big to hand over)
		}
		if (IsA(From, RealType) == 1)
		{
			To.Kind = FAny::EKind::Real;
			To.Real = ToReal(From);
			return true;
		}
		if (IsA(From, TextType) == 1)
		{
			const char* Words = ToText(From);
			To.Kind = FAny::EKind::Text;
			To.Text = Words ? Words : "";
			return Words != nullptr;
		}
		const FSize Many = Deep < 6 ? SeqSize(From) : -1;
		if (Many < 0)
		{
			return false;
		}
		To.Kind = FAny::EKind::List;
		To.List.resize(static_cast<size_t>(Many));
		for (FSize i = 0; i < Many; ++i)
		{
			FObj* Item = SeqItem(From, i);
			const bool bGood = Item && Take(Item, To.List[static_cast<size_t>(i)], Deep + 1);
			if (Item)
			{
				DecRef(Item);
			}
			if (!bGood)
			{
				return false;
			}
		}
		return true;
	}

	FObj* Give(const FAny& A)
	{
		switch (A.Kind)
		{
		case FAny::EKind::Bool: return FromBool(A.Whole ? 1 : 0);
		case FAny::EKind::Int: return FromInt(A.Whole);
		case FAny::EKind::Real: return FromReal(A.Real);
		case FAny::EKind::Text: return FromText(A.Text.c_str(), static_cast<FSize>(A.Text.size()), "replace");
		case FAny::EKind::List:
		{
			FObj* T = NewTuple(static_cast<FSize>(A.List.size()));
			for (size_t i = 0; i < A.List.size(); ++i)
			{
				TupleSet(T, static_cast<FSize>(i), Give(A.List[i]));
			}
			return T;
		}
		default: break;
		}
		IncRef(None);
		return None;
	}

	FDo Do = nullptr;
	bool bReady = false;
	FObj* Every = nullptr;
	FObj* Error = nullptr;

	void (*SetPath)(const wchar_t*) = nullptr;
	void (*Initialize)(int) = nullptr;
	int (*RunString)(const char*) = nullptr; // (really a macro over PyRun_SimpleStringFlags in the headers, but the library has both)
	FObj* (*AddModule)(const char*) = nullptr;
	FObj* (*NewFunction)(FMethod*, FObj*, FObj*) = nullptr;
	int (*SetAttr)(FObj*, const char*, FObj*) = nullptr;
	FObj* (*GetAttr)(FObj*, const char*) = nullptr;
	FObj* (*CallObject)(FObj*, FObj*) = nullptr;
	FObj* (*NewTuple)(FSize) = nullptr;
	int (*TupleSet)(FObj*, FSize, FObj*) = nullptr;
	FSize (*SeqSize)(FObj*) = nullptr;
	FObj* (*SeqItem)(FObj*, FSize) = nullptr;
	FObj* (*FromReal)(double) = nullptr;
	double (*ToReal)(FObj*) = nullptr;
	FObj* (*FromInt)(long long) = nullptr;
	long long (*ToInt)(FObj*) = nullptr;
	FObj* (*FromBool)(long) = nullptr;
	FObj* (*FromText)(const char*, FSize, const char*) = nullptr;
	const char* (*ToText)(FObj*) = nullptr;
	int (*IsA)(FObj*, FObj*) = nullptr;
	void (*SetError)(FObj*, const char*) = nullptr;
	void (*ClearError)() = nullptr;
	FObj* (*HasError)() = nullptr;
	void (*IncRef)(FObj*) = nullptr;
	void (*DecRef)(FObj*) = nullptr;
	FObj* None = nullptr;
	FObj* BoolType = nullptr;
	FObj* IntType = nullptr;
	FObj* RealType = nullptr;
	FObj* TextType = nullptr;
};
}
