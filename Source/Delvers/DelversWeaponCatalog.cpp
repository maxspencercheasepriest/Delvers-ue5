#include "DelversWeaponCatalog.h"
TArray<FDelversWeaponDefinition> UDelversWeaponCatalog::Definitions(){
 TArray<FDelversWeaponDefinition> Out;
 auto Add=[&](const TCHAR* Id,const TCHAR* Name,const TCHAR* Ammo,int32 Cap,float Delay,float Reload,float Shell=0,bool Auto=false){
 FDelversWeaponDefinition D; D.Id=FName(Id); D.DisplayName=Name; D.Ammo=FName(Ammo); D.Capacity=Cap; D.FireDelay=Delay; D.ReloadSeconds=Reload; D.ShellReloadSeconds=Shell; D.bAutomatic=Auto; Out.Add(D);
 };
 Add(TEXT("pump"),TEXT("Trench Gun"),TEXT("shells"),5,.85f,0,.55f);
 Add(TEXT("sawnoff"),TEXT("Sawn-off Coach Gun"),TEXT("shells"),2,.3f,1.9f);
 Add(TEXT("revolver"),TEXT("Service Revolver"),TEXT("pistol"),6,.4f,2.6f);
 Add(TEXT("rifle"),TEXT("Short Magazine Rifle"),TEXT("rifle"),4,1.3f,3);
 Add(TEXT("clockwork_revolver"),TEXT("Self-loading Pistol (trials pattern)"),TEXT("pistol"),8,.28f,2.2f);
 Add(TEXT("gatling_pistol"),TEXT("Trench Sweeper (prototype)"),TEXT("pistol"),18,.1f,3.2f,0,true);
 Add(TEXT("hand_cannon"),TEXT("Signal Mortar Pistol"),TEXT("shells"),1,.5f,2.4f);
 Add(TEXT("steam_rifle"),TEXT("Gas-operated Rifle (prototype)"),TEXT("rifle"),6,.55f,3.4f);
 Add(TEXT("mosin"),TEXT("Three-line Rifle (captured)"),TEXT("rifle"),5,1.3f,3);
 Add(TEXT("nambu"),TEXT("Officer's Automatic (foreign)"),TEXT("pistol"),8,.3f,2.2f);
 Add(TEXT("lewis"),TEXT("Lewis Gun"),TEXT("rifle"),47,.11f,5,0,true);
 Add(TEXT("crossbow"),TEXT("Raiding Crossbow"),TEXT("bolts"),3,.9f,3);
 return Out;
}
int32 UDelversWeaponCatalog::ReserveCapacity(FName Ammo){
 if(Ammo==FName(TEXT("shells")))return 30;
 if(Ammo==FName(TEXT("pistol")))return 36;
 if(Ammo==FName(TEXT("rifle")))return 20;
 if(Ammo==FName(TEXT("bolts")))return 12;
 return 0;
}