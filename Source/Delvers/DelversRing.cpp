#include "DelversRing.h"
TArray<FDelversRingCell> UDelversRing::GeneratedCells(){
 const FVector2D Rows[]={{5600,12400},{12400,17000},{17000,25000},{25000,33000},{33000,41000},{41000,49000},{49000,56000},{0,5600}};
 TArray<FDelversRingCell> Out;
 for(int32 R=0;R<8;++R){
 const float Step=R==7?60.f:R==0?30.f:R<=2?15.f:7.5f;
 for(int32 S=0;S<FMath::RoundToInt(360.f/Step);++S){
 if(R==0&&(S==0||S==11))continue;
 FDelversRingCell C; C.Id=R*100+S; C.RadiusCm=Rows[R]; C.AngleDegrees=FVector2D(S*Step,(S+1)*Step); Out.Add(C);
 }}
 return Out;
}
FString UDelversRing::WardAtAngle(float Degrees){
 static const TCHAR* Names[]={TEXT("Gallery Ward"),TEXT("Foundry Ward"),TEXT("Ossuary Ward"),TEXT("Lantern Ward"),TEXT("Sump Ward"),TEXT("Chapel Ward")};
 const float A=FMath::Fmod(FMath::Fmod(Degrees+30.f,360.f)+360.f,360.f);
 return Names[FMath::FloorToInt(A/60.f)%6];
}
FVector UDelversRing::PolarPosition(float RadiusCm,float Degrees,float HeightCm){
 const float A=FMath::DegreesToRadians(Degrees); return FVector(RadiusCm*FMath::Cos(A),RadiusCm*FMath::Sin(A),HeightCm);
}
float UDelversRing::DistanceToCell(FVector P,const FDelversRingCell& C){
 const float A=FMath::RadiansToDegrees(FMath::Atan2(P.Y,P.X));
 const float Mid=(C.AngleDegrees.X+C.AngleDegrees.Y)*0.5f;
 const float D=FMath::FindDeltaAngleDegrees(Mid,A);
 const float Closest=Mid+FMath::Clamp(D,-(C.AngleDegrees.Y-C.AngleDegrees.X)*0.5f,(C.AngleDegrees.Y-C.AngleDegrees.X)*0.5f);
 const FVector Unit=PolarPosition(1,Closest,0);
 const float R=FMath::Clamp(FVector::DotProduct(FVector(P.X,P.Y,0),Unit),C.RadiusCm.X,C.RadiusCm.Y);
 return FVector::Dist2D(P,Unit*R);
}