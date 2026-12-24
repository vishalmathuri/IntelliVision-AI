import {createContext,useContext,useEffect,useMemo,useState,type ReactNode} from "react";
const API=import.meta.env.VITE_API_BASE_URL??"http://localhost:8000/api/v1";
type User={id:string;email:string;role:string;is_active:boolean};
type Auth={user:User|null;ready:boolean;registrationEnabled:boolean;apiFetch:(url:string,init?:RequestInit)=>Promise<Response>;logout:()=>Promise<void>;login:(e:string,p:string)=>Promise<void>;register:(e:string,p:string)=>Promise<void>};
const Ctx=createContext<Auth|null>(null);
export function AuthProvider({children}:{children:ReactNode}){const[user,setUser]=useState<User|null>(null);const[token,setToken]=useState<string|null>(null);const[ready,setReady]=useState(false);const[registrationEnabled,setRegistrationEnabled]=useState(false);
async function parseAuth(r:Response){const d=await r.json().catch(()=>({detail:"Authentication failed."}));if(!r.ok)throw new Error(d.detail??"Authentication failed.");setToken(d.access_token);setUser(d.user);}
async function login(email:string,password:string){await parseAuth(await fetch(API+"/auth/login",{method:"POST",credentials:"include",headers:{"Content-Type":"application/json"},body:JSON.stringify({email,password})}));}
async function register(email:string,password:string){await parseAuth(await fetch(API+"/auth/register",{method:"POST",credentials:"include",headers:{"Content-Type":"application/json"},body:JSON.stringify({email,password})}));}
async function refresh(){const r=await fetch(API+"/auth/refresh",{method:"POST",credentials:"include"});if(!r.ok){setToken(null);setUser(null);return null;}const d=await r.json();setToken(d.access_token);setUser(d.user);return d.access_token as string;}
async function logout(){await fetch(API+"/auth/logout",{method:"POST",credentials:"include"});setToken(null);setUser(null);}
async function apiFetch(url:string,init:RequestInit={}){const headers=new Headers(init.headers);if(token)headers.set("Authorization","Bearer "+token);let r=await fetch(url,{...init,headers});if(r.status===401){const fresh=await refresh();if(fresh){headers.set("Authorization","Bearer "+fresh);r=await fetch(url,{...init,headers});}}return r;}
useEffect(()=>{let live=true;Promise.all([fetch(API+"/auth/config").then(r=>r.json()).catch(()=>({registration_enabled:false})),refresh()]).then(([cfg])=>{if(live)setRegistrationEnabled(Boolean(cfg.registration_enabled));}).finally(()=>{if(live)setReady(true);});return()=>{live=false;}},[]);
const value=useMemo(()=>({user,ready,registrationEnabled,apiFetch,logout,login,register}),[user,ready,registrationEnabled,token]);return <Ctx.Provider value={value}>{children}</Ctx.Provider>;}
export function useAuth(){const v=useContext(Ctx);if(!v)throw new Error("useAuth must be used within AuthProvider");return v;}
