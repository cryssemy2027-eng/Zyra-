#!/usr/bin/env python3
# ZYRA V5.23.71 — Identidade das Páginas no Feed principal.
# Base V5.15: Grupos, Market, Eventos e Descobrir preservados.
# Requer apenas Python 3; HTML, CSS e JavaScript estão incorporados.
# A base de dados ZYRA.db é criada automaticamente na primeira execução.

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import sqlite3
import smtplib
import ssl
from email.message import EmailMessage
import secrets
import threading
import traceback
import shutil
import hashlib
import hmac
import secrets
import time
import re
import os

# Em alojamento, o fornecedor define PORT e o volume persistente pode ser /data.
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("ZYRA_DATA_DIR", str(BASE_DIR))).expanduser().resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = Path(os.environ.get("ZYRA_DB_PATH", str(DATA_DIR / "ZYRA.db"))).expanduser().resolve()
MAX_BODY = 18 * 1024 * 1024

HTML = '<!doctype html>\n<html lang="pt">\n<head>\n<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="theme-color" content="#08040e"><title>ZYRA — V5.23.57</title>\n<style>\n:root{--bg:#08040e;--panel:#180e23;--panel2:#21132f;--line:#49235f;--purple:#8b20ff;--pink:#ed35c7;--txt:#fff;--muted:#bdaaca;--glow:0 0 18px #a52cff55}\n*{box-sizing:border-box}html,body{margin:0;min-height:100%;background:var(--bg);color:var(--txt);font-family:system-ui,Arial,sans-serif}body{padding-bottom:86px}.app{max-width:760px;margin:auto;min-height:100vh;background:radial-gradient(ellipse at 50% -15%,#36104d 0,transparent 43%),#08040e}\nbutton,input,textarea,select{font:inherit}button{cursor:pointer;color:inherit}.top{position:sticky;top:0;z-index:10;background:#09040ef2;backdrop-filter:blur(15px);padding:12px 15px 7px;border-bottom:1px solid #281438}.topline{display:flex;align-items:center;justify-content:space-between;gap:10px}.brand{display:flex;align-items:center;gap:10px}.logo{width:48px;height:48px;border-radius:15px;background:linear-gradient(135deg,#781cff,#f02bc4);display:grid;place-items:center;font-weight:950;font-size:36px;font-style:italic;box-shadow:var(--glow)}.brand h1{font-size:25px;letter-spacing:1px;margin:0}.brand small{display:block;color:#d8c6e8;font-size:12px}.topactions{display:flex;gap:8px}.round{width:43px;height:43px;border-radius:50%;background:linear-gradient(135deg,#791aff,#e82bc4);font-size:25px;border:0;box-shadow:var(--glow)}.tabs{display:flex;justify-content:space-between;margin-top:12px}.tab{flex:1;background:none;color:#c65bff;font-size:23px;padding:7px 0;border-bottom:3px solid transparent}.tab.active{color:white;border-color:#ee32d0;text-shadow:0 0 12px #d02cff}.screen{display:none;padding:14px 12px}.screen.active{display:block}.composer{display:flex;align-items:center;gap:9px;background:#171020;border:1px solid #40234f;border-radius:20px;padding:10px;margin-bottom:14px}.avatar{width:45px;height:45px;flex:0 0 45px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#751aff,#ed36c8);font-weight:800;border:2px solid #bd4aff;overflow:hidden}.avatar img{width:100%;height:100%;object-fit:cover}.composer input{min-width:0;flex:1;background:#29202f;border:1px solid #584267;color:white;border-radius:28px;padding:13px 14px;outline:none}.pill,.primary{border:0;border-radius:25px;padding:11px 15px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:750;white-space:nowrap}.stories{display:flex;gap:10px;overflow-x:auto;padding:3px 1px 14px;scrollbar-width:none}.story{width:112px;height:164px;flex:0 0 112px;border-radius:18px;border:1px solid #8c3ab0;overflow:hidden;position:relative;background:linear-gradient(145deg,#6a24a3,#ec4fc7 55%,#181020);background-size:cover;background-position:center}.story:nth-child(3){background-image:linear-gradient(145deg,#2689c8,#201c55)}.story:nth-child(4){background-image:linear-gradient(145deg,#a86a40,#22162c)}.story:after{content:"";position:absolute;inset:35% 0 0;background:linear-gradient(transparent,#000b)}.story strong{position:absolute;z-index:1;left:9px;bottom:10px;font-size:13px;text-shadow:0 1px 5px #000}.story .count{position:absolute;z-index:2;top:8px;left:8px;background:#8e24ff;padding:4px 8px;border-radius:7px;font-weight:bold}.post{background:linear-gradient(145deg,#1d1029,#100a19);border:1px solid #5b287b;border-radius:21px;overflow:hidden;margin:4px 0 16px;box-shadow:0 5px 18px #0006}.posthead{display:flex;align-items:center;gap:10px;padding:12px}.posthead .meta{flex:1;min-width:0}.posthead b{font-size:15px}.muted{color:var(--muted);font-size:12px;margin-top:3px}.dots{background:none;border:0;font-size:21px;color:#d3b4e7}.posttext{font-size:15px;line-height:1.45;margin:0;padding:0 14px 13px;white-space:pre-wrap}.postimg{width:100%;min-height:205px;max-height:430px;object-fit:cover;display:block;background:linear-gradient(135deg,#49205e,#a53c9a,#21132d)}.postplaceholder{height:220px;display:grid;place-items:center;text-align:center;padding:20px;background:linear-gradient(135deg,#49205e,#a53c9a,#21132d);font-weight:800;font-size:21px}.postactions{display:flex;justify-content:space-around;gap:2px;padding:10px 3px;border-top:1px solid #432254;color:#d7c3e7;font-size:12px}.postactions button{background:none;border:0;padding:6px 2px}.postactions button.on{color:#ff55d7}.comments{padding:8px 13px;border-top:1px solid #432254}.commentline{font-size:13px;padding:5px 0;color:#e8d9f2}.commentform{display:flex;gap:7px}.commentform input{flex:1;min-width:0;background:#100a18;color:white;border:1px solid #533765;border-radius:20px;padding:9px 12px}.commentform button{background:#7620ce;border:0;border-radius:18px;padding:7px 12px}.bottom{position:fixed;z-index:12;bottom:0;left:0;right:0;max-width:760px;margin:auto;padding:8px 5px calc(8px + env(safe-area-inset-bottom));background:#170d22f5;border:1px solid #6a2a88;border-bottom:0;border-radius:22px 22px 0 0;display:flex;justify-content:space-around;align-items:center;box-shadow:0 -6px 25px #0008}.navbtn{background:none;border:0;color:#c8b0dc;display:flex;flex-direction:column;align-items:center;gap:3px;font-size:11px;min-width:48px}.navbtn span{font-size:22px}.navbtn.active{color:#ed45df}.createNav{width:58px;height:58px;border-radius:50%;font-size:34px;background:linear-gradient(135deg,#7e1cff,#ee2bc4);box-shadow:var(--glow);margin-top:-24px;border:0}.title{font-size:25px;margin:7px 4px 16px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:11px}.tile{min-height:124px;border-radius:20px;padding:16px;background:linear-gradient(145deg,#251535,#160d20);border:1px solid #412451;text-align:left}.tile .ico{display:block;font-size:30px;color:#c044ff;margin-bottom:11px}.tile b{font-size:16px}.profilecover{height:150px;border-radius:19px;background:linear-gradient(120deg,#330d54,#8b20ff,#ed39c5);background-size:cover;background-position:center;margin-bottom:-40px}.profilehead{display:flex;align-items:flex-end;gap:14px;padding:0 14px 14px;min-width:0}.profilehead .avatar{width:88px;height:88px;flex:0 0 88px;font-size:26px;border:4px solid #170d22;box-shadow:0 4px 18px #0008}.profilehead>div{min-width:0;flex:1;padding-bottom:7px}.profilehead h2{margin:0 0 6px;font-size:clamp(21px,6vw,29px);line-height:1.15;overflow-wrap:anywhere}.profile-info-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:12px 0}.profile-info-chip{background:#291638;border:1px solid #4b2a60;border-radius:12px;padding:9px 10px;min-width:0}.profile-info-chip b{display:block;font-size:11px;color:#c9a9dc;margin-bottom:3px}.profile-info-chip span{display:block;overflow-wrap:anywhere;font-size:13px}.profiletabs{gap:4px;overflow-x:auto;justify-content:flex-start}.profiletabs button{padding:9px 13px;border-radius:18px;white-space:nowrap}.profiletabs button.active{background:linear-gradient(100deg,#801bff,#e52ac5);color:white}.card{background:#1b1028;border:1px solid #54276f;border-radius:18px;padding:15px;margin:11px 0}.profiletabs{display:flex;justify-content:space-around;color:#d5bce8;padding:13px 0;border-bottom:1px solid #47235e}.profiletabs button{background:none;border:0;color:inherit}.rowline{display:flex;align-items:center;gap:12px;padding:13px 4px;border-bottom:1px solid #382044}.rowline:last-child{border:0}.rowline .ico{font-size:22px;color:#cb45ff;width:30px}.field{width:100%;padding:12px 13px;border:1px solid #604071;background:#100a18;color:white;border-radius:13px;margin:6px 0;outline:none}.empty{padding:32px 15px;text-align:center;color:#c9b3dc;background:#1a1025;border:1px solid #422451;border-radius:18px}.modalback{position:fixed;inset:0;z-index:30;background:#000b;display:none;align-items:flex-end;justify-content:center}.modalback.show{display:flex}.modal{width:min(100%,620px);max-height:90vh;overflow:auto;background:#1a1025;border:1px solid #71338e;border-radius:24px 24px 0 0;padding:19px 16px calc(23px + env(safe-area-inset-bottom));box-shadow:0 0 30px #000}.modal h2{margin:0 0 12px}.modal textarea{min-height:105px;resize:vertical}.modalactions{display:flex;gap:9px;margin-top:9px}.modalactions button{flex:1;padding:12px;border-radius:14px;background:#392348;border:0}.modalactions .primary{background:linear-gradient(100deg,#801bff,#e52ac5)}.badge{background:#e91e63;border-radius:20px;padding:2px 6px;font-size:10px}.storyviewer{height:65vh;border-radius:18px;background:linear-gradient(145deg,#6b20bd,#e832bf);display:grid;place-items:center;font-size:25px;font-weight:800;text-align:center;padding:25px}.small{font-size:12px;color:var(--muted)}.actions{display:flex;gap:8px;flex-wrap:wrap}.actions button{background:#352044;border:1px solid #58316f;border-radius:12px;padding:10px}.toggle{accent-color:#b22bff}\n@media(min-width:650px){.screen{padding:20px}.postimg{max-height:480px}.grid{grid-template-columns:repeat(3,1fr)}.story{width:125px;flex-basis:125px}}\n\n.svgicon{width:25px;height:25px;display:block;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto}\n.tabs{gap:4px;margin-top:12px;align-items:center;border:0}.tab{appearance:none;-webkit-appearance:none;position:relative;display:grid;place-items:center;min-height:43px;padding:7px 0;color:#f5eaff;background:transparent;border:0!important;border-radius:0;box-shadow:none;outline:0}.tab .svgicon{width:27px;height:27px}.tab.active{color:#d65aff;border:0!important;box-shadow:none;text-shadow:0 0 12px #c44cff}.tab.active:after{content:\'\';position:absolute;bottom:-1px;left:22%;right:22%;height:3px;border-radius:4px;background:linear-gradient(90deg,#8b20ff,#ed35c7);box-shadow:0 0 10px #d22bff}\n.notify{position:absolute;top:-1px;right:calc(50% - 25px);min-width:19px;height:19px;padding:0 5px;border-radius:20px;background:#ed234e;color:white;font-size:10px;font-style:normal;font-weight:800;display:grid;place-items:center;border:1px solid #170d22}.notify.wide{min-width:30px}\n.photoBtn{display:flex;align-items:center;gap:7px;padding:10px 14px}.photoBtn .svgicon{width:20px;height:20px}\n.bottom{left:10px;right:10px;bottom:9px;width:auto;max-width:680px;margin:auto;padding:9px 10px calc(9px + env(safe-area-inset-bottom));border:1px solid #343039;border-radius:42px;background:rgba(39,38,42,.96);backdrop-filter:blur(18px);display:flex;justify-content:space-between;gap:5px;align-items:center;box-shadow:0 9px 30px #0009}\n.zyraMini{width:49px;height:49px;flex:0 0 49px;border:0;border-radius:50%;background:#343238;color:#c55aff;font-size:31px;font-weight:950;font-style:italic}.zyraMini.active{background:linear-gradient(135deg,#8424ff,#df3bc8);color:#fff;box-shadow:0 0 17px #a22cff55}\n.navbtn{position:relative;min-width:0;flex:1;min-height:54px;border:0;border-radius:20px;color:#f2edf5;justify-content:center;gap:5px;font-size:11px;padding:5px 2px}.navbtn .svgicon{width:25px;height:25px}.navbtn small{font-size:11px;line-height:1.1}\n.navbtn.active{background:linear-gradient(135deg,#8424ff,#df3bc8);color:white;box-shadow:0 0 17px #a22cff55}\n.navbtn.createNav{flex:0 0 54px;width:54px;height:54px;min-height:54px;margin:0;border-radius:50%;background:linear-gradient(135deg,#8522ff,#e735c8);color:white;box-shadow:0 0 18px #a52cff77}.navbtn.createNav .svgicon{width:31px;height:31px}\n.dot{position:absolute;top:7px;right:calc(50% - 19px);width:9px;height:9px;border-radius:50%;background:#ed244e}.ico .svgicon{width:34px;height:34px;stroke-width:2.1;color:#c44cff}\nbody{padding-bottom:105px}\n@media(max-width:370px){.bottom{left:5px;right:5px;padding-left:6px;padding-right:6px}.zyraMini{width:42px;height:42px;flex-basis:42px}.navbtn{border-radius:15px}.navbtn small{font-size:10px}.navbtn.createNav{flex-basis:48px;width:48px;height:48px;min-height:48px}}\n\n\n.account-tools-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:8px 0 4px}\n.account-tool{min-height:145px;border:1px solid #35213f;border-radius:19px;background:linear-gradient(145deg,#21132e,#190f23);padding:14px 12px;text-align:left;display:flex;flex-direction:column;align-items:flex-start;gap:9px}\n.account-tool:active{transform:scale(.985);border-color:#a33cff}\n.account-tool .tool-icon{font-size:29px;line-height:1;color:#d04cff;text-shadow:0 0 12px #b42cff66}\n.account-tool b{font-size:16px;color:#fff}\n.account-tool small{font-size:12px;line-height:1.35;color:#bdaaca}\nbody.zyra-light .account-tool{background:#fff;border-color:#dfc9eb}\nbody.zyra-light .account-tool b{color:#21132d}\nbody.zyra-light .account-tool small{color:#715d80}\n\n.settings-group{background:#160d20;border:1px solid #382044;border-radius:17px;margin:12px 0;padding:8px 13px}\n.settings-group h3{font-size:14px;color:#d65aff;margin:7px 3px 5px}\n.setting-row{width:100%;display:flex;align-items:center;gap:12px;padding:13px 3px;background:transparent;border:0;border-bottom:1px solid #302039;color:#fff;text-align:left;min-height:58px}\n.setting-row:last-child{border-bottom:0}\n.setting-row>span:nth-child(2){flex:1;min-width:0}\n.setting-row b{display:block;font-size:14px;font-weight:650}\n.setting-row small{display:block;color:#bdaaca;font-size:11px;margin-top:3px;line-height:1.35}\n.setting-icon{width:31px;flex:0 0 31px;text-align:center;color:#d04cff;font-size:22px}\n.chev{font-size:24px;color:#bdaaca}\n.setting-select{max-width:125px;background:#2a1937;color:white;border:1px solid #58316f;border-radius:10px;padding:8px;font-size:12px}\n.settings-intro{background:linear-gradient(120deg,#251238,#35134a);border-color:#6b2b8b}\n.settings-foot{text-align:center;color:#c34cff;padding:14px;font-size:13px}\n.danger-row b,.danger-row .setting-icon{color:#ff7897}\n\n\nbody.zyra-light{--bg:#f5effa;--txt:#21132d;--muted:#715d80;background:#f5effa;color:#21132d}\nbody.zyra-light .app{background:#f5effa}\nbody.zyra-light .top{background:#f7f0fcf2}\nbody.zyra-light .post,body.zyra-light .card,body.zyra-light .settings-group{background:#fff;color:#21132d}\nbody.zyra-light .bottom{background:rgba(245,239,250,.97)}\nbody.zyra-light .setting-row{color:#21132d}\nbody.zyra-light .setting-row small{color:#715d80}\nbody.zyra-light .composer{background:#fff}\nbody.zyra-light .composer input{background:#f1eaf6;color:#21132d}\n\n\n.db-status{position:fixed;right:12px;bottom:94px;z-index:30;padding:5px 9px;border-radius:14px;background:#21132f;border:1px solid #57316c;color:#d8b4fe;font-size:10px;opacity:.9}\n\n\n.app{display:none}.app.authenticated{display:block}\n.auth-screen{position:fixed;inset:0;z-index:100;background:radial-gradient(ellipse at 50% 0%,#35104d 0,transparent 48%),#08040e;display:flex;align-items:center;justify-content:center;padding:22px;overflow:auto}\n.auth-card{width:min(100%,430px);background:linear-gradient(145deg,#21112f,#110a19);border:1px solid #653080;border-radius:27px;padding:25px 21px;box-shadow:0 0 35px #a52cff30}\n.auth-brand{display:flex;align-items:center;justify-content:center;gap:12px;margin:4px 0 22px}\n.auth-logo{width:62px;height:62px;border-radius:19px;background:linear-gradient(135deg,#781cff,#f02bc4);display:grid;place-items:center;font-weight:950;font-size:46px;font-style:italic;box-shadow:var(--glow)}\n.auth-brand h1{font-size:30px;margin:0;letter-spacing:1px}.auth-brand small{color:#d8c6e8}\n.auth-card h2{font-size:23px;margin:9px 0 5px;text-align:center}.auth-sub{color:#c8b3d9;text-align:center;font-size:13px;margin:0 0 18px}\n.auth-input{width:100%;padding:14px 15px;margin:6px 0;border:1px solid #604071;background:#100a18;color:#fff;border-radius:14px;outline:none}\n.auth-input:focus{border-color:#d34bff;box-shadow:0 0 0 2px #a52cff30}\n.auth-submit{width:100%;padding:14px;border:0;border-radius:15px;margin-top:12px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:800;color:#fff}\n.auth-switch{display:block;width:100%;margin-top:15px;background:transparent;border:0;color:#d86aff;padding:10px}\n.auth-error{min-height:18px;color:#ff8dbb;font-size:12px;text-align:center;margin-top:9px}\n.auth-foot{text-align:center;color:#9f8aaf;font-size:11px;margin:17px 0 0}\n\n\n.avatarTap{border:2px solid #a84cff;cursor:pointer}.nameLink{background:none;border:0;color:#fff;font-weight:750;padding:0;text-align:left}.miniAction{background:#352044;border:1px solid #653080;color:#ead8f5;border-radius:12px;padding:8px 10px;font-size:12px}.chatThread{background:#160d20;border:1px solid #54276f;border-radius:18px;overflow:hidden}.chatHead{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:12px;border-bottom:1px solid #48245d}.messageList{height:55vh;min-height:280px;max-height:600px;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:9px}.bubble{max-width:82%;padding:10px 13px;border-radius:17px;background:#30203d;align-self:flex-start;overflow-wrap:anywhere}.bubble.mine{align-self:flex-end;background:linear-gradient(130deg,#7620e8,#c52bbd)}.bubble small{display:block;font-size:10px;opacity:.75;margin-top:4px;text-align:right}.sendMessage{display:flex;gap:7px;align-items:center;padding:9px;border-top:1px solid #48245d}.sendMessage .field{margin:0;min-width:0}.profilePost{margin-top:10px}.body.zyra-light .nameLink{color:#21132d}\n.attachMessage{border:1px solid #63317c;border-radius:13px;min-width:42px;height:42px;font-size:23px;color:#df8cff;background:#281638}.logout-group{border-color:#71304b;background:linear-gradient(145deg,#21101f,#170d20)}.danger-row{color:#ff9ab2!important}.danger-row .setting-icon,.danger-row b{color:#ff7897!important}.message-photo{display:block;max-width:min(230px,68vw);max-height:280px;object-fit:cover;border-radius:12px;margin:2px 0 5px}.message-status{display:block;font-size:10px;opacity:.78;text-align:right;margin-top:4px}\n.reaction-bar{display:flex;justify-content:space-around;align-items:center;gap:4px;padding:9px 5px;border-top:1px solid #432254;flex-wrap:wrap}\n.reaction-btn{display:flex;align-items:center;justify-content:center;gap:4px;min-width:42px;padding:7px 8px;border:1px solid transparent;border-radius:14px;background:#24152f;color:#fff}\n.reaction-btn span{font-size:19px;line-height:1.1}.reaction-btn small{font-size:11px;color:#d9c5e6}\n.reaction-btn.on{border-color:#d34bff;background:#47205e;box-shadow:0 0 10px #a52cff55}\nbody.zyra-light .reaction-btn{background:#f1e7f8;color:#21132d}body.zyra-light .reaction-btn.on{background:#ead3fa;border-color:#a34bd2}\n\n.zyra-engagement{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 14px;color:#cbb8d9;font-size:12px;min-height:34px}\n.zyra-reaction-summary{display:flex;align-items:center;gap:3px}.zyra-reaction-summary>span:not(.zyra-engagement-count){font-size:16px;filter:drop-shadow(0 1px 3px #0008)}.zyra-engagement-count{margin-left:4px;color:#d9c6e5}\n.zyra-post-actions{display:flex;align-items:center;justify-content:space-around;gap:0;padding:7px 5px;border-top:1px solid #432254;border-bottom:1px solid #432254;font-size:13px}\n.zyra-post-actions button{flex:1;min-height:40px;border-radius:12px;color:#d9c8e6;font-weight:650;white-space:nowrap}\n.zyra-post-actions button.on{color:#ed58dc;background:#54206455}.zyra-action-icon{font-size:18px;margin-right:4px;vertical-align:-1px}\n.zyra-post-actions .zyra-picker-toggle{flex:0 0 27px;min-width:27px;color:#bdaaca;font-size:17px}\n.zyra-reaction-picker{display:flex;justify-content:space-around;gap:5px;padding:9px 12px;background:linear-gradient(90deg,#1a1026,#291338,#1a1026);border-top:1px solid #432254}\n.zyra-reaction-choice{border:0;background:#342044;border-radius:50%;width:39px;height:39px;font-size:22px;box-shadow:0 2px 8px #0005}\n.zyra-reaction-choice:active{transform:scale(1.16)}\n\n/* V5.3 — correção da estrutura do cartão de publicação */\n.posthead{display:flex;align-items:center;width:100%;min-width:0}\n.post-user-link{width:100%;max-width:100%;min-width:0}\n.posttext{display:block;width:100%;min-width:0;overflow-wrap:anywhere}\n.postimg{display:block;width:100%;height:auto;max-width:100%;min-width:0;object-fit:contain}\n.postplaceholder{display:grid;width:100%;min-width:0}\n.zyra-engagement{display:flex;width:100%;min-width:0}\n.zyra-post-actions{display:flex;width:100%;min-width:0}\n/* V5.2 — acabamento visual das interações, mensagens e perfil */\n.zyra-post-actions{padding:9px 8px;gap:7px}.zyra-post-actions button{display:flex;align-items:center;justify-content:center;gap:7px;min-height:47px;border:1px solid #59316f;background:linear-gradient(145deg,#251331,#1a1024);border-radius:15px;font-size:13px;transition:transform .15s,border-color .15s}.zyra-post-actions button:active{transform:scale(.97)}.zyra-post-actions .zyra-picker-toggle{flex:0 0 42px;min-width:42px;color:#e7b8ff;font-size:19px}.zyra-action-icon{width:21px;height:21px;display:inline-flex;align-items:center;justify-content:center;margin:0}.zyra-action-icon svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}.post-user-link{display:flex;align-items:center;gap:10px;min-width:0;flex:1;background:none;border:0;padding:0;text-align:left;color:inherit}.post-user-link .meta{min-width:0}.post-user-link b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.session-card{padding:20px;border:1px solid #63317c;border-radius:23px;background:linear-gradient(145deg,#21102f,#160d21);box-shadow:0 8px 24px #0005}.session-card-head{display:flex;align-items:center;gap:11px;margin-bottom:10px}.session-card-icon{width:46px;height:46px;border-radius:15px;display:grid;place-items:center;background:linear-gradient(135deg,#7d1cff,#e52bc5);font-size:23px;box-shadow:0 0 18px #a52cff55}.session-card p{color:#cbb8d9;font-size:14px;line-height:1.5;margin:8px 0 18px}.session-end{width:100%;min-height:55px;border:0;border-radius:18px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:800;font-size:17px;box-shadow:0 6px 20px #9a27ff45}.chat-topline{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:15px}.chat-topline .title{margin:0}.chat-top-actions{display:flex;gap:8px}.chat-top-actions button{width:42px;height:42px;border-radius:50%;border:1px solid #71358e;background:#241331;color:#e9c8ff;font-size:20px}.chatRow{width:100%;min-height:86px;margin:7px 0;padding:11px 13px;border:1px solid #422451;border-radius:22px;background:linear-gradient(120deg,#1b1029,#130b1d);box-shadow:0 4px 13px #0004;text-align:left;display:flex;align-items:center;gap:12px}.chatRow .avatar{width:54px;height:54px;flex-basis:54px;font-size:19px;border:2px solid #a43bdb;box-shadow:0 0 12px #9425dc33}.chatRow-main{flex:1;min-width:0}.chatRow-name{display:flex;align-items:center;justify-content:space-between;gap:7px}.chatRow-name b{font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.chatRow-time{font-size:11px;color:#ad96bf;white-space:nowrap}.chatRow-preview{display:block;margin-top:5px;color:#bca9cc;font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.chatRow-end{display:flex;flex-direction:column;align-items:flex-end;gap:8px}.chat-unread{min-width:21px;height:21px;padding:0 6px;border-radius:20px;background:linear-gradient(135deg,#8b20ff,#ed35c7);display:grid;place-items:center;font-size:11px;font-weight:800}.chatAvatarPhoto{width:100%;height:100%;object-fit:cover}.chatRow:active{border-color:#bd55f0;transform:scale(.99)}@media(max-width:390px){.zyra-post-actions{gap:4px}.zyra-post-actions button{font-size:11px;gap:4px}.chatRow{padding:9px;gap:9px}}\n\n/* V5.4 — tema claro suave, com contraste e identidade ZYRA */\nbody.zyra-light,body.zyra-light html{background:#f3eef8;color:#24152f}\nbody.zyra-light .app{background:radial-gradient(ellipse at 50% -15%,#ead7fb 0,transparent 46%),#f5f0f8;color:#24152f}\nbody.zyra-light .top{background:rgba(250,247,253,.96);border-bottom-color:#e1d3eb}\nbody.zyra-light .brand h1{color:#24152f}body.zyra-light .brand small{color:#725d80}\nbody.zyra-light .tab{color:#77528e}body.zyra-light .tab.active{color:#8b20d9}\nbody.zyra-light .composer{background:#fff;border-color:#d9c7e6;box-shadow:0 4px 16px #4c236411}\nbody.zyra-light .composer input{background:#f5f0f8;color:#24152f;border-color:#d6c5e2}\nbody.zyra-light .post{background:#fff;color:#24152f;border-color:#ddc9e9;box-shadow:0 5px 18px #4b246014}\nbody.zyra-light .posthead,body.zyra-light .posttext{color:#24152f}\nbody.zyra-light .muted,body.zyra-light .small{color:#756381}\nbody.zyra-light .postactions{border-color:#eadff0;color:#574568}\nbody.zyra-light .postactions button{color:#59466a}\nbody.zyra-light .zyra-post-actions button{background:#f8f3fb;border-color:#e2d3ec;color:#59466a}\nbody.zyra-light .zyra-post-actions button.on{background:#f1e2fb;color:#a322c9;border-color:#d5a9eb}\nbody.zyra-light .zyra-engagement{color:#665374}\nbody.zyra-light .zyra-engagement-count{color:#665374}\nbody.zyra-light .zyra-reaction-picker{background:#f8f2fc;border-color:#e7d9ef}\nbody.zyra-light .zyra-reaction-choice{background:#eee2f7;color:#352044;box-shadow:0 2px 7px #44205018}\nbody.zyra-light .reaction-btn{background:#f1e7f8;color:#352044}\nbody.zyra-light .reaction-btn.on{background:#ead3fa;border-color:#a34bd2}\nbody.zyra-light .bottom{background:rgba(255,255,255,.96);border-color:#dfd1e8;box-shadow:0 -5px 24px #43204c18}\nbody.zyra-light .navbtn{color:#655274}body.zyra-light .navbtn.active{color:#a322d2}\nbody.zyra-light .card,body.zyra-light .settings-group,body.zyra-light .tile{background:#fff;color:#24152f;border-color:#dfd1e8;box-shadow:0 4px 14px #43204c0b}\nbody.zyra-light .settings-group h3{color:#9229c8}\nbody.zyra-light .setting-row{color:#24152f;border-color:#eee5f3}\nbody.zyra-light .setting-row small{color:#756381}\nbody.zyra-light .setting-icon,body.zyra-light .rowline .ico{color:#9b35d2}\nbody.zyra-light .profiletabs{color:#60466e;border-color:#e6d9ee}\nbody.zyra-light .profiletabs button{color:#60466e}\nbody.zyra-light .field,body.zyra-light .commentform input{background:#f7f2fa;color:#24152f;border-color:#d9c9e5}\nbody.zyra-light .comments{border-color:#eadff0}\nbody.zyra-light .commentline{color:#352044}\nbody.zyra-light .empty{background:#fff;color:#695578;border-color:#dfd1e8}\nbody.zyra-light .chatRow,body.zyra-light .chatThread{background:#fff;color:#24152f;border-color:#dfd1e8}\nbody.zyra-light .chatRow-preview{color:#756381}body.zyra-light .chatRow-time{color:#806d8c}\nbody.zyra-light .chatHead,body.zyra-light .sendMessage{border-color:#eadff0}\nbody.zyra-light .bubble{background:#eee5f4;color:#24152f}\nbody.zyra-light .bubble.mine{background:linear-gradient(130deg,#8b20ff,#d735c4);color:#fff}\nbody.zyra-light .modal{background:#fff;color:#24152f;border-color:#d9c5e7}\nbody.zyra-light .modalactions button{background:#eee5f4;color:#352044}\nbody.zyra-light .auth-screen{background:radial-gradient(ellipse at 50% 0%,#ead7fb 0,transparent 48%),#f5f0f8}\nbody.zyra-light .auth-card{background:#fff;color:#24152f;border-color:#dfd1e8}\nbody.zyra-light .auth-brand h1{color:#24152f}body.zyra-light .auth-brand small,body.zyra-light .auth-sub{color:#756381}\nbody.zyra-light .auth-input{background:#f7f2fa;color:#24152f;border-color:#d9c9e5}\nbody.zyra-light .auth-switch{color:#9229c8}\nbody.zyra-light .session-card{background:#fff;color:#24152f;border-color:#dfd1e8}\nbody.zyra-light .session-card p{color:#756381}\nbody.zyra-light .logout-group{background:#fff4f7;border-color:#f0c9d7}\nbody.zyra-light .nameLink{color:#24152f}\nbody.zyra-light .db-status{background:#fff;color:#6e4d80;border-color:#dfd1e8}\n\n.confirm-modal{border-radius:24px 24px 0 0}.danger-confirm{background:linear-gradient(100deg,#b4234b,#e44d79)!important;color:#fff!important}.profile-settings-card .rowline{align-items:center}.profile-settings-card .setting-row{margin-top:8px}\nbody.zyra-light .confirm-modal{background:#fff;color:#24152f}\n/* V5.5 icon-only actions and improved profile/search */\n.zyra-post-actions>button{min-width:54px;min-height:48px;display:inline-flex;align-items:center;justify-content:center;padding:10px 14px;border-radius:15px}.zyra-post-actions .zyra-action-icon{display:inline-flex;align-items:center;justify-content:center;font-size:23px;line-height:1}.zyra-post-actions .zyra-action-icon svg{width:23px;height:23px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.zyra-post-actions .zyra-picker-toggle{font-size:21px;color:#e5b5ff}.people-result-avatar{width:58px;height:58px;min-width:58px;border-radius:50%;overflow:hidden;border:2px solid #bd48ff;background:linear-gradient(135deg,#8b20ff,#ed39c5);display:flex;align-items:center;justify-content:center;color:white;font-weight:800;font-size:22px;padding:0}.people-result-avatar img{width:100%;height:100%;object-fit:cover}.public-profile-hero{padding:0 0 12px}.public-profile-hero .profilecover{height:175px;margin-bottom:-42px;border-radius:20px}.public-profile-hero .profilehead{position:relative;align-items:flex-end;padding:0 16px 16px;gap:14px}.public-profile-hero .profilehead .avatar{width:94px;height:94px;flex-basis:94px;border:4px solid #1a1025;box-shadow:0 5px 18px #0007}.public-profile-stats{display:flex;gap:20px;flex-wrap:wrap;padding:10px 14px;color:#d9c6e5;font-size:13px}.public-profile-bio{font-size:15px;line-height:1.5}.public-profile-actions{display:flex;gap:9px;flex-wrap:wrap;margin-top:12px}.public-profile-tabs{display:flex;justify-content:space-around;border-bottom:1px solid #47235e;margin:12px 0}.public-profile-tabs button{background:none;border:0;color:#d9c6e5;padding:12px 8px;font-weight:700}\n\n/* V5.6 — refinamento global, reações compactas, alertas reais e perfil */\n:root{color-scheme:dark}\n.zyra-engagement{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 12px;color:#cbb8d9;font-size:12px;min-height:32px}\n.zyra-reaction-summary{display:flex;align-items:center;gap:3px;min-width:0}.zyra-reaction-summary>span:not(.zyra-engagement-count){font-size:17px;margin-right:-2px}.zyra-engagement-count{font-size:12px;margin-left:3px;color:#cbb8d9}\n.zyra-reaction-picker{justify-content:center;gap:3px;padding:5px 7px}.zyra-reaction-choice{width:35px;height:35px;flex:0 0 35px;font-size:21px;padding:0;border:1px solid #57306b}\n.zyra-post-actions{gap:3px;padding:5px 6px}.zyra-post-actions>button{min-width:0;min-height:40px;padding:6px 8px;border-radius:12px;flex:1}.zyra-post-actions .zyra-picker-toggle{flex:0 0 34px;min-width:34px;padding:4px}\n.post{margin:6px 0 14px}.posthead{padding:12px 13px}.posttext{padding:0 14px 12px}.postimg{max-height:520px;object-fit:contain;background:#09060d}\n.alerts-heading{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:4px 2px 14px}.alerts-heading .title{margin:0}.notification-list{display:grid;gap:8px}.notification-item{display:flex;align-items:center;gap:11px;padding:12px;border:1px solid #4c2b61;border-radius:17px;background:linear-gradient(120deg,#21132f,#160d21);text-align:left;width:100%;color:inherit}.notification-item.unread{border-color:#a344d0;background:linear-gradient(120deg,#321744,#1b1028)}.notification-icon{width:43px;height:43px;flex:0 0 43px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#8422ff,#df35c5);font-size:20px}.notification-copy{flex:1;min-width:0}.notification-copy b{font-size:13px}.notification-copy p{margin:3px 0 0;color:#c7b5d5;font-size:12px;line-height:1.35}.notification-copy small{display:block;color:#9d88ad;font-size:10px;margin-top:4px}.notification-dot{width:8px;height:8px;border-radius:50%;background:#ee3bc9;flex:0 0 8px}\n.profilecover{position:relative;overflow:hidden;border:1px solid #6e398a;box-shadow:0 7px 22px #0003}.profilehead{position:relative;z-index:1}.profilehead h2{font-size:22px}.profilehead .avatar{box-shadow:0 5px 18px #0007}.profile-summary-card{padding:16px}.profile-stats-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin:12px 0}.profile-stat{padding:10px 5px;text-align:center;border:1px solid #4e2c63;border-radius:13px;background:#ffffff08}.profile-stat b{display:block;font-size:17px}.profile-stat small{font-size:10px;color:var(--muted)}.profile-action-row{display:flex;gap:8px;flex-wrap:wrap}.profile-action-row button{flex:1;min-width:130px}\nbutton:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid #dc65ff;outline-offset:2px}.primary:disabled,button:disabled{opacity:.55;cursor:not-allowed}.screen{padding-top:16px}.title{letter-spacing:-.3px}.card,.tile,.post,.chatRow{transition:border-color .16s,box-shadow .16s}.empty{line-height:1.5}\n/* Modo claro lavanda: contraste consistente em todos os componentes */\nbody.zyra-light{background:#f2edf7;color:#24152f;color-scheme:light}\nbody.zyra-light .app{background:radial-gradient(ellipse at 50% -15%,#e7d6f4 0,transparent 48%),#f5f1f8;color:#24152f}\nbody.zyra-light .top{background:rgba(250,247,253,.97);border-color:#e1d5e9}body.zyra-light .brand small{color:#715f7e}\nbody.zyra-light .post,body.zyra-light .card,body.zyra-light .tile,body.zyra-light .composer,body.zyra-light .chatRow,body.zyra-light .notification-item{background:#fff;color:#281a32;border-color:#dfd2e8;box-shadow:0 4px 15px #43204c0c}\nbody.zyra-light .notification-item.unread{background:#f4eafb;border-color:#c99cdd}\nbody.zyra-light .notification-copy p{color:#665575}body.zyra-light .notification-copy small{color:#806d8c}\nbody.zyra-light .zyra-post-actions{border-color:#eadff0}body.zyra-light .zyra-post-actions>button{background:#f7f2fa;border-color:#e5d9ed;color:#59466a}\nbody.zyra-light .zyra-post-actions>button.on{background:#f0e1fa;border-color:#c99cde;color:#9229c8}\nbody.zyra-light .zyra-reaction-picker{background:#f8f3fb;border-color:#e7d9ef}body.zyra-light .zyra-reaction-choice{background:#fff;border-color:#e3d5eb}\nbody.zyra-light .zyra-engagement{color:#665374}body.zyra-light .profile-stat{background:#faf7fc;border-color:#e6d9ee}body.zyra-light .profile-stat small{color:#766483}\nbody.zyra-light .profiletabs{border-color:#e5d9ed}body.zyra-light .profiletabs button{color:#60466e}\nbody.zyra-light .bottom{background:rgba(255,255,255,.97);border-color:#dfd1e8}body.zyra-light .navbtn{color:#665575}body.zyra-light .navbtn.active{color:#9b2dcc}\nbody.zyra-light .field,body.zyra-light .commentform input,body.zyra-light .composer input{background:#f8f4fa;color:#24152f;border-color:#d9cbe3}\nbody.zyra-light .comments{border-color:#eadff0}body.zyra-light .commentline{color:#352044}body.zyra-light .muted,body.zyra-light .small{color:#756381}\nbody.zyra-light .modal{background:#fff;color:#24152f;border-color:#dfd1e8}body.zyra-light .modalactions button:not(.primary){background:#f0e8f5;color:#352044}\n@media(max-width:390px){.zyra-post-actions{gap:2px;padding:4px}.zyra-post-actions>button{min-height:38px;padding:5px}.zyra-post-actions .zyra-picker-toggle{flex-basis:30px;min-width:30px}.alerts-heading{align-items:flex-start}.alerts-heading .miniAction{font-size:10px;padding:7px}}\n/* V5.7 */\n.chatThread{background:#08060d;border:1px solid #45215e;border-radius:22px;overflow:hidden;box-shadow:0 8px 28px #0006}.chatHead{position:sticky;top:0;z-index:2;display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:10px;padding:12px;background:rgba(15,8,22,.97);border-bottom:1px solid #422050}.chatHead .chat-person{min-width:0;display:flex;align-items:center;gap:10px}.chatHead .chat-person-meta{min-width:0;display:flex;flex-direction:column;gap:2px}.chatHead .chat-person-meta b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.presence-label{font-size:11px;color:#aaa0b5}.presence-dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#85818b;margin-right:5px}.presence-dot.online{background:#27d980;box-shadow:0 0 8px #27d98088}.messageList{height:calc(100dvh - 255px);min-height:320px;max-height:680px;padding:14px 12px 20px;gap:10px;background:radial-gradient(ellipse at 50% 100%,#25103633,transparent 55%),#08060d}.bubble{max-width:82%;padding:10px 13px;border-radius:18px 18px 18px 5px;background:#21192b;color:#f6effa;box-shadow:0 2px 7px #0004;font-size:14px;line-height:1.4}.bubble.mine{border-radius:18px 18px 5px 18px;background:linear-gradient(125deg,#7119df,#c522c5);color:white}.bubble small{font-size:10px;opacity:.72}.sendMessage{display:flex;gap:7px;align-items:center;padding:9px;background:#100a17;border-top:1px solid #422050}.sendMessage .field{height:45px;border-radius:25px;background:#21172a;border-color:#4c315d;padding:10px 14px}.sendMessage .primary{height:45px;width:45px;min-width:45px;padding:0;border-radius:50%;font-size:20px}.attachMessage{border:0;border-radius:50%;min-width:42px;height:42px;background:#29133e;color:#d96bff}.chatRow{border:1px solid #35213f;border-radius:19px;background:linear-gradient(145deg,#1c1225,#100b17);margin:7px 0;padding:11px;min-height:75px}.chatRow .avatar{position:relative}.chatRow .avatar:after{content:\'\';position:absolute;right:0;bottom:1px;width:10px;height:10px;border:2px solid #171020;border-radius:50%;background:#85818b}.chatRow .avatar.is-online:after{background:#27d980}.notification-item{border-radius:15px;margin:6px 0;background:#1b1125;border:1px solid #3b244a;padding:12px}.notification-item.unread{border-color:#9238c5;background:#241331}.zyra-reaction-picker{gap:4px!important;padding:5px 7px!important;justify-content:flex-start!important;flex-wrap:nowrap!important;overflow-x:auto}.zyra-reaction-choice{width:39px!important;height:39px!important;min-width:39px!important;padding:3px!important;border-radius:13px!important;font-size:22px!important}.zyra-post-actions{gap:0!important;padding:5px 2px!important}.zyra-post-actions button{min-width:0!important;flex:1;padding:5px 1px!important}.zyra-post-actions .zyra-picker-toggle{flex:0 0 38px!important}\nbody.zyra-light{--bg:#f3eef8;--panel:#fff;--panel2:#f7f2fb;--line:#dfd0e9;--txt:#21152b;--muted:#6f6179;background:#f3eef8;color:#21152b}body.zyra-light .app{background:linear-gradient(180deg,#f7f1fc,#eee7f5)}body.zyra-light .top{background:#fbf8fdf2;border-color:#e4d7eb;color:#24172e}body.zyra-light .brand small,body.zyra-light .muted,body.zyra-light .small{color:#71627b}body.zyra-light .post,body.zyra-light .card,body.zyra-light .settings-group,body.zyra-light .empty,body.zyra-light .tile{background:#fff;color:#24172e;border-color:#dfd1e8;box-shadow:0 3px 14px #39234a12}body.zyra-light .posttext,body.zyra-light .posthead b,body.zyra-light .setting-row,body.zyra-light .notification-copy{color:#24172e}body.zyra-light .composer{background:#fff;border-color:#dfd1e8}body.zyra-light .composer input,body.zyra-light .field,body.zyra-light .commentform input{background:#f8f4fb;color:#24172e;border-color:#d9c9e4}body.zyra-light .bottom{background:rgba(255,255,255,.96);border-color:#ded1e7;box-shadow:0 -5px 22px #35204418}body.zyra-light .navbtn{color:#62516d}body.zyra-light .navbtn.active{color:#8b20d8}body.zyra-light .chatThread{background:#f8f4fb;border-color:#dfd1e8}body.zyra-light .chatHead,body.zyra-light .sendMessage{background:#fff;border-color:#dfd1e8;color:#24172e}body.zyra-light .messageList{background:#f7f2fa}body.zyra-light .bubble{background:#e9e1ef;color:#24172e}body.zyra-light .bubble.mine{background:linear-gradient(125deg,#8a31e8,#d33cc4);color:#fff}body.zyra-light .chatRow{background:#fff;border-color:#e1d6e8;color:#24172e}body.zyra-light .notification-item{background:#fff;color:#24172e;border-color:#e1d6e8}body.zyra-light .notification-item.unread{background:#f4eaff;border-color:#c99ae8}\n.notification-avatar{overflow:hidden}.notification-avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}.message-emoji-picker{display:flex;flex-wrap:wrap;gap:5px;padding:9px 12px;background:#1b1026;border-top:1px solid #48245d}.message-emoji-picker button{width:38px;height:38px;border:0;border-radius:12px;background:#30203d;font-size:22px}.postimg{width:100%;height:auto;max-width:100%;max-height:70vh;min-height:0;object-fit:contain;object-position:center;background:#09060d}.profilecover{z-index:0}.public-profile-hero .profilehead{z-index:2}.public-profile-hero .profilehead h2{position:relative;z-index:3;text-shadow:0 1px 5px #0008}body.zyra-light .message-emoji-picker{background:#f8f3fb;border-color:#e7d9ef}body.zyra-light .message-emoji-picker button{background:#eee5f4}@media(max-width:390px){.message-emoji-picker{gap:3px;padding:7px}.message-emoji-picker button{width:34px;height:34px}}\n\n.loop-create-row{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 3px;color:#cbb3dd;font-size:12px}.loop-card{background:#120b1c;border:1px solid #5b287b;border-radius:20px;overflow:hidden;margin:10px 0 16px}.loop-card video{display:block;width:100%;max-height:72vh;min-height:220px;background:#050308;object-fit:contain}.loop-caption{padding:11px 13px;font-size:14px;white-space:pre-wrap}.loop-meta{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;color:#c5add8;font-size:11px}.loop-loading{display:flex;gap:9px;align-items:center;padding:12px;color:#d7b5ed}.loop-spinner{width:19px;height:19px;border:3px solid #6c3c83;border-top-color:#ed35c7;border-radius:50%;animation:zyraSpin .8s linear infinite}@keyframes zyraSpin{to{transform:rotate(360deg)}}.loop-upload-status{padding:12px;border:1px solid #57306e;border-radius:13px;margin:8px 0;color:#e6d4f1}\n/* ZYRA V5.23.15 — refinamento visual geral; apenas CSS */\n:root{--bg:#090610;--panel:#171020;--panel2:#21152e;--line:#503064;--purple:#922cff;--pink:#f044d0;--txt:#fff;--muted:#c2b1d0;--glow:0 8px 26px #a52cff24}\nhtml{scroll-behavior:smooth;color-scheme:dark}body{background:var(--bg);-webkit-tap-highlight-color:transparent}\n.app{background:radial-gradient(ellipse at 50% -15%,#3b1452 0,transparent 46%),linear-gradient(180deg,#0b0611,#090610 48%)}\n.top{background:rgba(11,6,17,.94);border-bottom-color:#352044}.logo{border:1px solid #ffffff20;box-shadow:0 5px 20px #a52cff30}\n.tab{transition:color .18s ease,border-color .18s ease}.screen{animation:zyraFadeIn .18s ease both}\n@keyframes zyraFadeIn{from{opacity:.72;transform:translateY(3px)}to{opacity:1;transform:translateY(0)}}\n.card,.post,.tile,.composer,.empty,.profile-info-chip{box-shadow:0 5px 18px #00000018}\n.card{background:linear-gradient(145deg,#1c1228,#15101d);border-color:#4c2b60}\n.tile{background:linear-gradient(145deg,#251635,#17101f);border-color:#49305a;transition:transform .16s ease,border-color .16s ease,box-shadow .16s ease}\n.post{border-color:#4c2b61;box-shadow:0 8px 24px #00000025}.profile-info-chip{background:linear-gradient(145deg,#2a1938,#21142c);border-color:#503264}\n.profilecover{border:1px solid #ffffff18;box-shadow:inset 0 -24px 38px #08040e20}\nbutton,input,textarea,select{-webkit-tap-highlight-color:transparent}\nbutton:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid #f044d0;outline-offset:2px}\n.field,.composer input,.commentform input{background:#120c1a;border-color:#503763}\n.field:focus,.composer input:focus,.commentform input:focus{border-color:#b64aff;box-shadow:0 0 0 3px #a52cff20}\n.primary,.pill,.round,.createNav{box-shadow:0 5px 17px #a52cff30;transition:filter .15s ease,transform .15s ease}\n.primary:active,.pill:active,.round:active,.createNav:active{transform:scale(.97);filter:brightness(1.08)}\n.bottom{background:rgba(23,13,34,.97);border-color:#503064;backdrop-filter:blur(18px)}\n.navbtn{transition:color .15s ease,transform .15s ease}.navbtn.active{color:#ff67df;text-shadow:0 0 12px #ed35c755}\n.modal{background:linear-gradient(160deg,#20132d,#160e20);border-color:#62347a}.profiletabs{border-bottom-color:#392349}\n@media(hover:hover){.tile:hover{transform:translateY(-2px);border-color:#8b42b0;box-shadow:0 9px 22px #0003}.primary:hover,.pill:hover{filter:brightness(1.08)}}\n@media(max-width:380px){.top{padding-left:10px;padding-right:10px}.brand h1{font-size:22px}.logo{width:43px;height:43px;font-size:32px}.screen{padding-left:9px;padding-right:9px}.grid{gap:8px}.tile{padding:12px}.profile-info-grid{gap:6px}}\n@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}\n\n</style></head>\n<body>\n<div class="auth-screen" id="authScreen">\n  <div class="auth-card">\n    <div class="auth-brand"><div class="auth-logo">Z</div><div><h1>ZYRA</h1><small>Criar, não só pensar.</small></div></div>\n    <h2 id="authTitle">Bem-vindo à ZYRA</h2>\n    <p class="auth-sub" id="authSubtitle">Entra na tua conta para continuar.</p>\n    <form id="authForm" onsubmit="submitAuth(event)">\n      <input class="auth-input" id="authName" autocomplete="name" placeholder="O teu nome" maxlength="60" style="display:none">\n      <input class="auth-input" id="authEmail" type="email" autocomplete="email" placeholder="E-mail" maxlength="254" required>\n      <input class="auth-input" id="authPassword" type="password" autocomplete="current-password" placeholder="Palavra-passe" minlength="8" maxlength="128" required>\n      <button class="auth-submit" id="authSubmit" type="submit">Entrar</button>\n    </form>\n    <button class="auth-forgot" id="zyraForgotPassword" type="button">Esqueceste-te da palavra-passe?</button>\n    <div class="auth-error" id="authError" role="status"></div>\n    <button class="auth-switch" id="authSwitch" type="button" onclick="toggleAuthMode()">Ainda não tens conta? Criar conta</button>\n    <p class="auth-foot">ZYRA · Connect to the World</p>\n  </div>\n</div>\n<div class="app" id="zyraApp">\n<header class="top"><div class="topline"><div class="brand"><div class="logo">Z</div><div><h1>ZYRA</h1><small>Criar, não só pensar.</small></div></div><div class="topactions"><button class="round" onclick="openCreate()">＋</button><button class="round" onclick="go(\'search\')">⌕</button><button class="round" onclick="go(\'menu\')">☰</button></div></div>\n<div class="tabs">\n<button class="tab active" aria-label="Início" onclick="go(\'home\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="m3 10 9-7 9 7v10h-6v-7H9v7H3z"/></svg></button>\n<button class="tab" aria-label="Amigos" onclick="go(\'friends\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-4M16 3a4 4 0 0 1 0 8"/></svg><i class="notify" id="friendTabBadge" style="display:none"></i></button>\n<button class="tab" aria-label="Conversas" onclick="go(\'messages\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-9 8.5 9 9 0 0 1-4-.9L3 21l2-4.6A8.5 8.5 0 1 1 21 11.5Z"/></svg></button>\n<button class="tab" aria-label="Loops" onclick="go(\'loops\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="m10 8 6 4-6 4z"/></svg></button>\n<button class="tab" aria-label="Alertas" onclick="go(\'alerts\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/></svg><i class="notify" id="alertTabBadge" style="display:none"></i></button>\n<button class="tab" aria-label="Estatísticas" data-screen="stats" onclick="go(\'stats\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4"/><path d="M7 16v-4h3v4M14 16V7h3v9"/></svg></button></div></header>\n<main>\n<section id="home" class="screen active">\n<div class="composer composer-expanded"><button type="button" class="avatar avatarTap" id="miniAvatar" aria-label="Abrir o meu perfil" onclick="go(\'profile\')">C</button><div class="composer-main"><input id="quickPostText" placeholder="O que queres partilhar hoje?" maxlength="5000" onkeydown="if(event.key===\'Enter\'&&!event.shiftKey){event.preventDefault();quickTextPost()}"><div class="composer-tools"><button class="composer-tool" onclick="openPhotoComposer()" aria-label="Adicionar fotografia"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7.5h3l1.5-2h7l1.5 2h3A1.5 1.5 0 0 1 21.5 9v9A1.5 1.5 0 0 1 20 19.5H4A1.5 1.5 0 0 1 2.5 18V9A1.5 1.5 0 0 1 4 7.5Z"/><circle cx="12" cy="13" r="3.5"/></svg> Foto</button><button class="composer-tool" onclick="openLoopFromCreate()">▶ Loop</button><button class="composer-publish" onclick="quickTextPost()">Publicar</button></div></div></div>\n<div class="stories" id="stories"><div class="story" onclick="openStoryCreate()"><span class="count">＋</span><strong>Adicionar história</strong></div><div class="story" onclick="viewStory(\'Caiper Tugano\')"><span class="count">3</span><strong>Caiper Tugano</strong></div><div class="story" onclick="viewStory(\'Oportunidades\')"><span class="count">3</span><strong>Oportunidades</strong></div><div class="story" onclick="viewStory(\'Yuna\')"><span class="count">1</span><strong>Yuna</strong></div></div>\n<div id="feed"></div>\n</section>\n<section id="menu" class="screen"><h2 class="title">ZYRA</h2><div class="card" onclick="go(\'profile\')"><div style="display:flex;align-items:center;gap:13px"><div class="avatar" id="menuAvatar">C</div><div><b id="menuName" style="font-size:19px">Cris</b><div class="small">Ver meu perfil</div></div><span style="margin-left:auto;font-size:26px">›</span></div></div><div class="grid">\n<button class="tile" onclick="go(\'friends\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-4M16 3a4 4 0 0 1 0 8"/></svg></span><b>Amigos</b></button><button class="tile" onclick="go(\'messages\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-9 8.5 9 9 0 0 1-4-.9L3 21l2-4.6A8.5 8.5 0 1 1 21 11.5Z"/></svg></span><b>Conversas</b></button><button class="tile" onclick="go(\'loops\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="m10 8 6 4-6 4z"/></svg></span><b>ZYRA Loops</b></button><button class="tile" onclick="go(\'groups\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-4M16 3a4 4 0 0 1 0 8"/></svg></span><b>Grupos</b></button><button class="tile" onclick="go(\'market\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10h18l-1.5-6h-15zM5 10v10h14V10M9 20v-6h6v6"/></svg></span><b>ZYRA Market</b></button><button class="tile" onclick="go(\'saved\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v19l-6-4-6 4z"/></svg></span><b>Salvos</b></button><button class="tile" onclick="go(\'events\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 2v6M17 2v6M3 10h18"/></svg></span><b>Eventos</b></button><button class="tile" onclick="go(\'live\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="11" r="2"/><path d="M12 18v4M8 22h8M5 7a10 10 0 0 0 0 8M19 7a10 10 0 0 1 0 8M2 4a14 14 0 0 0 0 14M22 4a14 14 0 0 1 0 14"/></svg></span><b>Diretos</b></button><button class="tile" onclick="go(\'ai\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="3"/><path d="M8 7V4h8v3M8 13h.01M16 13h.01M9 17h6"/></svg></span><b>ZYRA AI</b></button><button class="tile" onclick="go(\'alerts\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/></svg></span><b>Alertas <span class="badge" id="alertBadge" style="display:none">0</span></b></button><button class="tile" onclick="go(\'settings\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19 15l2 1-2 4-2-1-2 1v2h-5v-2l-2-1-2 1-2-4 2-1v-2l-2-1 2-4 2 1 2-1V6h5v2l2 1 2-1 2 4-2 1z"/></svg></span><b>Configurações</b></button><button class="tile" onclick="go(\'help\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9.6 9a2.5 2.5 0 1 1 4.3 1.7c-1.2 1.1-1.9 1.4-1.9 3M12 17h.01"/></svg></span><b>Ajuda</b></button></div><div class="session-card" style="margin-top:20px"><div class="session-card-head"><span class="session-card-icon">⇥</span><div><b style="font-size:19px">Sessão</b><div class="small">Acesso à tua conta</div></div></div><p>A tua conta ZYRA está ligada neste dispositivo. Podes terminar a sessão quando quiseres.</p><button class="session-end" onclick="logoutZYRA()">Terminar sessão</button></div><p style="text-align:center;color:#c34cff;margin:25px">ZYRA · Connect to the World</p></section>\n<section id="profile" class="screen"><div class="profilecover" id="profileCover"></div><div class="profilehead"><button type="button" class="avatar avatarTap" id="profileAvatar" aria-label="Editar fotografia do perfil" onclick="editProfile()">C</button><div><h2 id="profileName">Cris</h2><span class="small"><button type="button" class="friend-count-link" onclick="openProfileFriends()"><b id="profileFriendCount">0</b> amigos</button> · <b id="profilePostCount">0</b> publicações</span></div></div><div class="card"><div id="bioText">Criar, não só pensar.</div><div class="small" id="profileCitySummary">📍 Localização não indicada</div><div class="profile-info-grid"><div class="profile-info-chip"><b>IDENTIFICAÇÃO</b><span id="profileAccountLabel">Membro ZYRA</span></div><div class="profile-info-chip"><b>PRIVACIDADE</b><span id="profileInfoVisibilitySummary">Público</span></div></div><div class="actions"><button class="primary" onclick="editProfile()">Editar perfil</button><button onclick="shareProfile()">↗ Partilhar perfil</button></div></div><div class="profiletabs"><button onclick="profileFilter(\'all\')">Tudo</button><button onclick="profileFilter(\'photo\')">Fotos</button><button onclick="profileFilter(\'loop\')">Loops</button><button onclick="profileFilter(\'mention\')">Menções</button></div><div class="loop-create-row"><span>Vídeos curtos da tua comunidade</span><button class="primary" onclick="openLoopPicker()">＋ Criar Loop</button><input id="loopFileInput" type="file" accept="video/mp4,video/webm,video/quicktime" hidden onchange="uploadLoop(this)"></div><div id="profilePosts" class="empty">As tuas publicações aparecerão aqui.</div><div class="card profile-settings-card"><div style="display:flex;align-items:center;justify-content:space-between;gap:10px"><b>Definições do perfil</b><button class="miniAction" onclick="editProfile()">Editar</button></div><div class="rowline"><span class="ico">✎</span><span><b>Informações pessoais</b><small class="small" style="display:block">Atualiza o teu nome, biografia, cidade e fotografias</small></span></div><div class="rowline"><span class="ico">◉</span><span style="flex:1"><b>Visibilidade das publicações</b><small class="small" style="display:block">Escolhe quem pode ver as tuas publicações</small></span><span class="small" id="profileAudienceLabel">Público</span></div><div class="rowline"><span class="ico">🔔</span><span style="flex:1"><b>Pedidos de amizade</b><small class="small" style="display:block">Permitir que outras pessoas te enviem pedidos</small></span><span class="small" id="profileFriendRequestsLabel">Ativos</span></div><button class="setting-row" style="width:100%" onclick="go(\'settings\')"><span class="setting-icon">⚙</span><span><b>Mais definições e privacidade</b><small>Controla a tua conta e experiência</small></span><span class="chev">›</span></button></div><div class="card"><b>Informações pessoais</b><div class="rowline"><span class="ico">⌖</span><span id="profileCity">Luanda</span></div><div class="rowline"><span class="ico">✉</span><span id="profileEmail">E-mail da conta</span></div><div class="rowline"><span class="ico">▤</span><span>ID da conta: <b id="profileAccountId">—</b></span></div><div class="rowline"><span class="ico">◉</span><span>Visibilidade: <b id="profileVisibility">Público</b></span></div></div></section>\n<section id="publicProfile" class="screen"><button class="miniAction" onclick="go(\'friends\')">← Voltar</button><div class="public-profile-hero"><div class="profilecover" id="publicCover"></div><div class="profilehead"><div class="avatar" id="publicAvatar">Z</div><div><h2 id="publicName">Perfil</h2><span class="small">Membro da comunidade ZYRA</span></div></div></div><div class="card"><div class="public-profile-bio" id="publicBio">Ainda não adicionou uma biografia.</div><div class="small" style="margin:8px 0">📍 <span id="publicCity">Localização não indicada</span></div><div id="publicPresence" class="presence-label"></div><div class="public-profile-stats"><span><button type="button" class="friend-count-link" onclick="openProfileFriends(window.zyraViewedProfileId)"><b id="publicFriends">0</b> amigos</button></span><span id="publicMemberLabel">Perfil ZYRA</span></div><div class="public-profile-actions" id="publicActions"></div></div><h3 class="title">Publicações</h3><div id="publicPosts" class="empty">A carregar publicações...</div></section><section id="search" class="screen"><h2 class="title">Pesquisar</h2><input class="field" id="searchInput" placeholder="Pessoas, publicações, grupos..." oninput="searchAll()"><div id="searchResults" class="empty">Pesquisa pessoas e publicações da comunidade ZYRA.</div></section>\n<section id="friends" class="screen"><h2 class="title">Amigos</h2><div class="card"><b>Descobrir pessoas</b><p class="small">Pesquisa contas da comunidade e envia pedidos de amizade.</p><input class="field" id="peopleSearch" placeholder="Pesquisar pessoas pelo nome" oninput="searchPeople()"><div id="peopleResults" class="empty">Escreve para encontrar pessoas na ZYRA.</div></div><div class="card"><b>Pessoas que talvez conheças</b><p class="small">Sugestões com base em amigos em comum. A tua privacidade continua a ser respeitada.</p><div id="suggestedPeople" class="empty">A carregar sugestões...</div></div><div class="card"><b>Pedidos recebidos</b><div id="friendRequests" class="empty">A carregar pedidos...</div></div><div class="card"><b>Os meus amigos</b><div id="friendList" class="empty">A carregar amigos...</div></div><div class="card"><b>Comunidades ZYRA</b><p class="small">Os teus grupos têm uma área própria para publicações, fotografias e conversas.</p><button class="primary" onclick="go(&quot;groups&quot;)" >Abrir Grupos ZYRA</button></div></section>\n<section id="messages" class="screen"><div class="chat-topline"><h2 class="title">Conversas <span style="color:#d44cff">Zyra</span></h2><div class="chat-top-actions"><button onclick="loadChats()" aria-label="Atualizar conversas">⟳</button><button onclick="go(\'search\')" aria-label="Pesquisar pessoas">⌕</button></div></div><div class="chat-notes-heading"><b>Notas e amigos</b><small>Partilha uma nota rápida</small></div><div id="chatNotesRail" class="chat-notes-rail"><div class="note-rail-loading">A carregar amigos...</div></div><div id="chatList"><div class="empty">Ainda não tens conversas. Abre o perfil de um amigo e toca em SMS para começar.</div></div><div id="chatThread" class="chatThread" style="display:none"><div class="chatHead"><button class="miniAction" onclick="closeChat()" aria-label="Voltar">‹</button><div class="chat-person"><span id="chatAvatar" class="avatar">Z</span><span class="chat-person-meta"><b id="chatTitle">Conversa</b><small id="chatPresence" class="presence-label">A verificar...</small></span></div><button class="miniAction" onclick="viewUserProfile(activeChatId)" aria-label="Abrir perfil">⋮</button></div><div id="messageList" class="messageList"></div><div id="messageEmojiPicker" class="message-emoji-picker" style="display:none"><button type="button" onclick="insertMessageEmoji(\'😊\')">😊</button><button type="button" onclick="insertMessageEmoji(\'😂\')">😂</button><button type="button" onclick="insertMessageEmoji(\'❤️\')">❤️</button><button type="button" onclick="insertMessageEmoji(\'😍\')">😍</button><button type="button" onclick="insertMessageEmoji(\'🥰\')">🥰</button><button type="button" onclick="insertMessageEmoji(\'🔥\')">🔥</button><button type="button" onclick="insertMessageEmoji(\'👍\')">👍</button><button type="button" onclick="insertMessageEmoji(\'🙏\')">🙏</button><button type="button" onclick="insertMessageEmoji(\'😢\')">😢</button><button type="button" onclick="insertMessageEmoji(\'😮\')">😮</button><button type="button" onclick="insertMessageEmoji(\'🎉\')">🎉</button><button type="button" onclick="insertMessageEmoji(\'💜\')">💜</button></div><div class="sendMessage"><input id="messageImage" type="file" accept="image/*" hidden onchange="previewMessageImage()"><button class="miniAction attachMessage" type="button" onclick="$(\'messageImage\').click()" title="Anexar fotografia">＋</button><input id="messageInput" class="field" maxlength="2000" placeholder="Mensagem..." onkeydown="if(event.key===\'Enter\'){event.preventDefault();sendDirectMessage()}"><button class="miniAction" type="button" onclick="toggleMessageEmojiPicker()" aria-label="Abrir emojis">☺</button><button class="primary" type="button" onclick="sendDirectMessage(event)" aria-label="Enviar mensagem">➤</button></div><div id="messageImagePreview" class="small" style="padding:0 12px 9px"></div></div></section>\n<section id="loops" class="screen"><h2 class="title">ZYRA Loops</h2><div class="empty">Vídeos curtos da comunidade aparecerão aqui.</div><div class="card"><b>Publicar um Loop</b><p class="small">A publicação de vídeo ainda precisa de armazenamento e servidor.</p><button class="primary" onclick="toast(\'Upload de vídeos ainda não configurado.\')">＋ Criar Loop</button></div></section>\n<section id="alerts" class="screen"><div class="alerts-heading"><div><h2 class="title">Notificações</h2><p class="small">Novidades e atividade da tua conta</p></div><button class="miniAction" onclick="markAllNotificationsRead()">Marcar tudo como lido</button></div><div id="notificationList" class="notification-list"><div class="empty">A carregar notificações...</div></div></section>\n<section id="groups" class="screen"><h2 class="title">Grupos</h2><div class="empty">Cria comunidades em torno dos teus interesses.</div><button class="primary" onclick="toast(\'A criação de grupos será ativada com a base de dados.\')">＋ Criar grupo</button></section>\n<section id="market" class="screen"><h2 class="title">ZYRA Market</h2><div class="empty">Espaço para descobrir produtos e serviços da comunidade.</div><button class="primary" onclick="toast(\'Os anúncios do Market precisam de backend.\')">＋ Criar anúncio</button></section>\n<section id="saved" class="screen"><h2 class="title">Salvos</h2><div id="savedPosts" class="empty">As publicações que guardares aparecerão aqui.</div></section>\n<section id="events" class="screen"><h2 class="title">Eventos</h2><div class="empty">Descobre eventos e encontros da comunidade.</div><button class="primary" onclick="toast(\'A criação de eventos será ativada futuramente.\')">＋ Criar evento</button></section>\n<section id="live" class="screen"><h2 class="title">Diretos</h2><div class="empty">Os diretos da comunidade aparecerão aqui.</div><button class="primary" onclick="toast(\'Transmissões ao vivo precisam de integração de vídeo.\')">Iniciar direto</button></section>\n<section id="ai" class="screen"><h2 class="title">ZYRA AI</h2><div class="card"><b>Assistente criativo</b><p class="small">Esta área está preparada visualmente. Para responder com IA será necessária uma ligação segura a um serviço de IA.</p><input class="field" placeholder="Escreve uma ideia..."><button class="primary" onclick="toast(\'A IA ainda não está ligada a um serviço.\')">Enviar</button></div></section>\n<section id="settings" class="screen">\n<h2 class="title">Configurações e privacidade</h2>\n<div class="card" id="zyraAdminEntry" style="display:none"><b>ZYRA · Painel profissional</b><p class="small">Indicadores da plataforma, denúncias e moderação.</p><button class="primary" onclick="openZYRAAdmin()">Abrir painel de administração</button><div id="zyraAdminPanel"></div></div><div class="card settings-intro"><b>Centro de configurações ZYRA</b><p class="small">Gere o teu acesso, segurança, privacidade e preferências da ZYRA.</p></div>\n<div class="settings-group">\n<h3>Conta e segurança</h3>\n<div class="account-tools-grid">\n<button class="account-tool" onclick="switchAccountMode(\'register\')"><span class="tool-icon">♙+</span><b>Criar conta</b><small>Registar uma nova conta ZYRA</small></button>\n<button class="account-tool" onclick="switchAccountMode(\'login\')"><span class="tool-icon">⇥</span><b>Iniciar sessão</b><small>Entrar noutra conta existente</small></button>\n<button class="account-tool" onclick="showAccountProtection()"><span class="tool-icon">♢</span><b>Proteção</b><small>Como protegemos a tua conta</small></button>\n<button class="account-tool" onclick="showIndividualAccount()"><span class="tool-icon">▤</span><b>Contas individuais</b><small>Os teus dados ficam separados</small></button>\n</div>\n</div>\n<div class="settings-group">\n<h3>Conta</h3>\n<button class="setting-row" onclick="editProfile()"><span class="setting-icon">♙</span><span><b>Informações do perfil</b><small>Nome, biografia, cidade e fotografias</small></span><span class="chev">›</span></button>\n<button class="setting-row" onclick="showSettingInfo(\'Conta e acesso\',\'A gestão real de palavra-passe, e-mail de recuperação e sessões exige autenticação e um servidor seguro. Esta demonstração não recolhe palavras-passe.\')"><span class="setting-icon">⚙</span><span><b>Conta e acesso</b><small>Dados de acesso e segurança</small></span><span class="chev">›</span></button>\n<button class="setting-row" onclick="exportData()"><span class="setting-icon">⇩</span><span><b>Descarregar os meus dados</b><small>Exportar os dados guardados neste dispositivo</small></span><span class="chev">›</span></button>\n</div>\n<div class="settings-group">\n<h3>Preferências</h3>\n<label class="setting-row"><span class="setting-icon">🌙</span><span><b>Modo escuro</b><small>Manter o visual escuro da ZYRA</small></span><input class="toggle" id="prefDark" type="checkbox" checked onchange="savePreference(\'dark\',this.checked)"></label>\n<label class="setting-row"><span class="setting-icon">🔔</span><span><b>Notificações</b><small>Ativar avisos nesta demonstração</small></span><input class="toggle" id="prefNotifications" type="checkbox" checked onchange="savePreference(\'notifications\',this.checked)"></label>\n<label class="setting-row"><span class="setting-icon">▶</span><span><b>Reprodução automática de vídeos</b><small>Preferência para vídeos e Loops</small></span><input class="toggle" id="prefAutoplay" type="checkbox" onchange="savePreference(\'autoplay\',this.checked)"></label>\n<label class="setting-row"><span class="setting-icon">▤</span><span><b>Poupar dados</b><small>Preferir carregamento de mídia mais leve</small></span><input class="toggle" id="prefDataSaver" type="checkbox" onchange="savePreference(\'dataSaver\',this.checked)"></label>\n<div class="setting-row"><span class="setting-icon">🌐</span><span><b>Idioma</b><small>Idioma da interface</small></span><select class="setting-select" id="prefLanguage" onchange="savePreference(\'language\',this.value)"><option value="pt">Português</option><option value="en">English</option></select></div>\n</div>\n<div class="settings-group">\n<h3>Privacidade</h3>\n<div class="setting-row"><span class="setting-icon">◉</span><span><b>Quem pode ver as minhas publicações</b><small>Define o público predefinido</small></span><select class="setting-select" id="prefAudience" onchange="savePreference(\'audience\',this.value)"><option value="public">Público</option><option value="friends">Amigos</option><option value="private">Só eu</option></select></div>\n<div class="setting-row"><span class="setting-icon">♙</span><span><b>Visibilidade das informações do perfil</b><small>Controla quem vê a biografia e a localização</small></span><select class="setting-select" id="prefProfileInfoAudience" onchange="savePreference(\'profileInfoAudience\',this.value)"><option value="public">Público</option><option value="friends">Amigos</option><option value="private">Só eu</option></select></div>\n<label class="setting-row"><span class="setting-icon">☑</span><span><b>Permitir pedidos de amizade</b><small>Controla os pedidos de ligação</small></span><input class="toggle" id="prefFriendRequests" type="checkbox" checked onchange="savePreference(\'friendRequests\',this.checked)"></label>\n<button class="setting-row" onclick="showSettingInfo(\'Bloqueios\',\'A lista de utilizadores bloqueados será sincronizada quando a ZYRA tiver contas e servidor online.\')"><span class="setting-icon">⊘</span><span><b>Utilizadores bloqueados</b><small>Gerir quem não pode contactar-te</small></span><span class="chev">›</span></button>\n</div>\n<div class="settings-group">\n<h3>Ajuda e informações</h3>\n<button class="setting-row" onclick="go(\'help\')"><span class="setting-icon">?</span><span><b>Centro de ajuda</b><small>Ajuda para utilizar a ZYRA</small></span><span class="chev">›</span></button>\n<button class="setting-row" onclick="showSettingInfo(\'Sobre a ZYRA\',\'ZYRA — Criar, não só pensar.\\nConnect to the World.\\nVersão de demonstração local.\')"><span class="setting-icon">ⓘ</span><span><b>Sobre a ZYRA</b><small>Identidade e versão da aplicação</small></span><span class="chev">›</span></button>\n<button class="setting-row danger-row" onclick="clearLocalData()"><span class="setting-icon">⌫</span><span><b>Limpar dados deste dispositivo</b><small>Apagar publicações, histórias e preferências locais</small></span><span class="chev">›</span></button>\n</div>\n<div class="settings-group logout-group"><h3>Sessão</h3><button class="setting-row danger-row" onclick="logoutZYRA()"><span class="setting-icon">⇥</span><span><b>Terminar sessão</b><small>Sair da tua conta ZYRA neste dispositivo</small></span><span class="chev">›</span></button></div><p class="settings-foot">ZYRA · Connect to the World</p>\n</section>\n<section id="help" class="screen"><h2 class="title">Ajuda</h2><div class="empty">Centro de ajuda ZYRA<br><br>Esta é uma versão de demonstração local. Para ajuda sobre o protótipo, consulta as instruções do projeto.</div></section>\n<section id="stats" class="screen"><h2 class="title">Painel de estatísticas</h2><div class="card"><p class="small">Indicadores reais da plataforma e ferramentas de moderação. O acesso é reservado à conta administradora.</p><div id="zyraStatsPanel"><div class="empty">A carregar estatísticas…</div></div><button class="primary" onclick="openZYRAAdmin()">Atualizar painel</button></div></section>\n</main>\n<div class="modalback" id="confirmModal" role="dialog" aria-modal="true" aria-labelledby="confirmTitle"><div class="modal confirm-modal"><h2 id="confirmTitle">Confirmar ação</h2><p id="confirmMessage" class="small" style="font-size:14px;line-height:1.5"></p><div class="modalactions"><button id="confirmCancel" onclick="resolveZYRAConfirm(false)">Cancelar</button><button class="primary" id="confirmAccept" onclick="resolveZYRAConfirm(true)">Continuar</button></div></div></div><nav class="bottom" aria-label="Navegação principal">\n<button class="zyraMini active" aria-label="Início ZYRA" title="Início" onclick="go(\'home\',this)">Z</button>\n<button class="navbtn" onclick="go(\'search\',this)" aria-label="Pesquisar"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.8" cy="10.8" r="7.2"/><path d="m16 16 5 5"/></svg><small>Pesquisar</small></button>\n<button class="navbtn createNav" aria-label="Criar" onclick="openCreate()"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></button>\n<button class="navbtn" onclick="go(\'messages\',this)" aria-label="Conversas"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-9 8.5 9 9 0 0 1-4-.9L3 21l2-4.6A8.5 8.5 0 1 1 21 11.5Z"/></svg><i class="dot"></i><small>Conversas</small></button>\n<button class="navbtn" onclick="go(\'profile\',this)" aria-label="Perfil"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c.5-4.2 3.4-6.5 8-6.5s7.5 2.3 8 6.5"/></svg><small>Perfil</small></button>\n</nav></div>\n<div class="modalback" id="createModal" onclick="if(event.target===this)closeModal(\'createModal\')"><div class="modal"><h2>Criar publicação</h2><textarea id="postText" class="field" placeholder="O que queres criar hoje?"></textarea><label class="small">Imagem (opcional)</label><input id="postFile" type="file" accept="image/*" class="field"><div class="modalactions"><button onclick="closeModal(\'createModal\')">Cancelar</button><button class="primary" onclick="publish()">Publicar</button></div></div></div>\n<div class="modalback" id="storyModal" onclick="if(event.target===this)closeModal(\'storyModal\')"><div class="modal"><h2>Adicionar história</h2><input id="storyText" class="field" placeholder="Escreve uma história curta"><input id="storyFile" type="file" accept="image/*" class="field"><div class="modalactions"><button onclick="closeModal(\'storyModal\')">Cancelar</button><button class="primary" onclick="addStory()">Partilhar história</button></div></div></div>\n<div class="modalback" id="viewModal" onclick="if(event.target===this)closeModal(\'viewModal\')"><div class="modal"><div class="storyviewer" id="storyViewer">História</div><div class="modalactions"><button class="primary" onclick="closeModal(\'viewModal\')">Fechar</button></div></div></div>\n<div class="modalback" id="editModal" onclick="if(event.target===this)closeModal(\'editModal\')"><div class="modal"><h2>Editar perfil</h2><input id="editName" class="field" placeholder="Nome"><input id="editBio" class="field" placeholder="Biografia"><input id="editCity" class="field" placeholder="Cidade"><label class="small">Foto de perfil</label><input id="editAvatar" type="file" accept="image/*" class="field"><label class="small">Imagem de capa</label><input id="editCover" type="file" accept="image/*" class="field"><div class="modalactions"><button onclick="cancelProfileEdit()">Cancelar</button><button class="primary" onclick="saveProfile()">Guardar</button></div></div></div>\n<div id="dbStatus" class="db-status">ZYRA · Base local</div><div id="toast" style="position:fixed;z-index:50;bottom:100px;left:50%;transform:translateX(-50%);background:#3b2050;border:1px solid #a34bd2;border-radius:22px;padding:10px 16px;display:none;max-width:90%;text-align:center"></div>\n<script>\nconst $=id=>document.getElementById(id); let storeKey=\'zyra_local_v2\'; let currentUser=null; let authMode=\'login\';\nlet data={name:\'Cris\',bio:\'Criar, não só pensar.\',city:\'Luanda\',avatar:\'\',cover:\'\',posts:[],saved:[],stories:[]};\ntry{const old=JSON.parse(localStorage.getItem(storeKey)||\'null\');if(old)data={...data,...old}}catch(e){}\nconst defaults=[{id:\'demo1\',name:\'NguimbeFute\',time:\'2 h\',text:\'JONATHAN BUATU ULTRAPASSA VATA E TORNA-SE O 12.º ANGOLANO COM MAIS INTERNACIONALIZAÇÕES...\',image:\'\',likes:12,comments:[]},{id:\'demo2\',name:\'Angola Criativa\',time:\'5 h\',text:\'Partilha as tuas ideias, fotografias e momentos com a comunidade ZYRA.\',image:\'\',likes:7,comments:[]}];\nlet liked=new Set(), filter=\'all\';\nasync function socialRequest(path,method=\'GET\',payload=null){\n  const options={method,credentials:\'same-origin\',headers:{}};\n  if(payload!==null){options.headers[\'Content-Type\']=\'application/json\';options.body=JSON.stringify(payload)}\n  const response=await fetch(path,options);let result={};try{result=await response.json()}catch(e){}\n  if(!response.ok)throw new Error(result.error||\'Não foi possível concluir a operação.\');\n  return result;\n}\nconst SOCIAL_REACTIONS=[[\'❤️\',\'Amei\'],[\'😂\',\'Divertido\'],[\'😮\',\'Surpreso\'],[\'😢\',\'Triste\'],[\'😡\',\'Zangado\'],[\'🔥\',\'Incrível\']];\nfunction socialPostCard(p){\n  const comments=(p.comments||[]).map(c=>`<div class="commentline"><b>${esc(c.name)}:</b> ${esc(c.text)}</div>`).join(\'\');\n  const image=p.image?`<img class="postimg" src="${p.image}" alt="Imagem da publicação">`:`<div class="postplaceholder">ZYRA · CONNECT TO THE WORLD</div>`;\n  const counts=p.reaction_counts||{};\n  const totalReactions=Object.values(counts).reduce((sum,n)=>sum+(Number(n)||0),0);\n  const reactionSummary=SOCIAL_REACTIONS.filter(([emoji])=>(counts[emoji]||0)>0).slice(0,3).map(([emoji])=>`<span>${emoji}</span>`).join(\'\');\n  const selected=SOCIAL_REACTIONS.find(([emoji])=>emoji===p.my_reaction);\n  const likeIcon=selected?selected[0]:\'♡\';\n  const picker=SOCIAL_REACTIONS.map(([emoji,label])=>`<button class="zyra-reaction-choice" title="${label}" aria-label="${label}" onclick="setSocialReaction(${p.id},\'${emoji}\')">${emoji}</button>`).join(\'\');\n  const commentCount=(p.comments||[]).length;\n  return `<article class="post"><div class="posthead"><button class="post-user-link" onclick="viewUserProfile(${p.owner_id})" aria-label="Abrir perfil de ${esc(p.name)}"><div class="avatar">${p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase())}</div><div class="meta"><b>${esc(p.name)}</b><div class="muted">${esc(p.time)} · 🌐 Público</div></div></button></div><p class="posttext">${esc(p.text||\'\')}</p>${image}<div class="zyra-engagement"><div class="zyra-reaction-summary">${reactionSummary}<span class="zyra-engagement-count">${totalReactions||\'\'}</span></div><span>${commentCount?commentCount+\' comentário\'+(commentCount===1?\'\':\'s\'):\'\'}</span></div><div class="zyra-reaction-picker" id="reaction-picker-${p.id}" style="display:none">${picker}</div><div class="postactions zyra-post-actions"><button class="${selected?\'on\':\'\'}" title="${selected?selected[1]:\'Curtir\'}" aria-label="${selected?selected[1]:\'Curtir\'}" onclick="setSocialReaction(${p.id},\'❤️\')"><span class="zyra-action-icon">${likeIcon}</span></button><button title="Comentários" aria-label="Comentários" onclick="toggleComments(\'comments-social-${p.id}\')"><span class="zyra-action-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H5l-2 2v-6a7.5 7.5 0 1 1 17-3.5Z"/><path d="M8 10h8M8 14h5"/></svg></span></button><button title="Partilhar" aria-label="Partilhar" onclick="sharePost(${p.id})"><span class="zyra-action-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 16V3m0 0L7 8m5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg></span></button><button class="zyra-picker-toggle" title="Mais reações" aria-label="Mais reações" onclick="toggleSocialReactionPicker(${p.id})">⌄</button></div><div class="post-owner-tools"><button onclick="saveSocialPost(${p.id},this)">${p.is_saved?"✓ Guardado":"☆ Guardar"}</button>${currentUser&&Number(currentUser.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${p.id})">Editar</button><button onclick="deleteSocialPost(${p.id})">Apagar</button>`:`<button onclick="reportSocialPost(${p.id})">Denunciar</button>`}</div><div class="comments" id="comments-social-${p.id}" style="display:none">${comments}<div class="commentform"><input id="socialComment-${p.id}" placeholder="Escreve um comentário..."><button onclick="socialComment(${p.id})">Enviar</button></div></div></article>`;\n}\nasync function refreshNotificationBadges(){try{const r=await socialRequest(\'/api/social/notifications\');const n=r.unread||0;const alertBadge=$(\'alertBadge\'),tabBadge=$(\'alertTabBadge\');if(alertBadge){alertBadge.textContent=n>99?\'99+\':String(n);alertBadge.style.display=n?\'inline-block\':\'none\'}if(tabBadge){tabBadge.textContent=n>99?\'99+\':String(n);tabBadge.classList.toggle(\'wide\',n>9);tabBadge.style.display=n?\'grid\':\'none\'}const fr=await socialRequest(\'/api/social/friends\');const fb=$(\'friendTabBadge\');if(fb){const c=fr.requests.length;fb.textContent=c>99?\'99+\':String(c);fb.style.display=c?\'grid\':\'none\'}}catch(e){console.warn(\'Notificações:\',e.message)}}\nasync function loadNotifications(){try{const r=await socialRequest(\'/api/social/notifications\');const list=$(\'notificationList\');list.innerHTML=r.notifications.length?r.notifications.map(n=>`<button class="notification-item ${n.read_at?\'\':\'unread\'}" onclick="openNotification(${n.id},${n.actor_id||0},\'${n.kind}\')">${n.actor_avatar?`<span class="notification-icon notification-avatar"><img src="${n.actor_avatar}" alt=""></span>`:`<span class="notification-icon">${n.kind===\'friend_request\'?\'👥\':n.kind===\'friend_accepted\'?\'🤝\':n.kind===\'message\'?\'💬\':n.kind===\'comment\'?\'🗨️\':\'❤️\'}</span>`}<span class="notification-copy"><b>${esc(n.actor_name||\'ZYRA\')}</b><p>${esc(n.preview||n.body)}</p><small>${esc(n.time_label||\'\')}</small></span>${n.read_at?\'\':\'<i class="notification-dot"></i>\'}</button>`).join(\'\'):\'<div class="empty">Ainda não tens notificações. Quando alguém interagir contigo, vais encontrar o aviso aqui.</div>\';refreshNotificationBadges()}catch(e){$(\'notificationList\').innerHTML=\'<div class="empty">\'+esc(e.message)+\'</div>\'}}\nasync function openNotification(id,actorId,kind){try{await socialRequest(\'/api/social/notifications/read\',\'POST\',{id});if(kind===\'friend_request\')go(\'friends\');else if(kind===\'message\'&&actorId)openChat(actorId);else if(actorId)viewUserProfile(actorId);else loadNotifications();refreshNotificationBadges()}catch(e){toast(e.message)}}\nasync function markAllNotificationsRead(){try{await socialRequest(\'/api/social/notifications/read\',\'POST\',{all:true});await loadNotifications();toast(\'Notificações marcadas como lidas.\')}catch(e){toast(e.message)}}\nasync function loadSocialFeed(){\n  try{const r=await socialRequest(\'/api/social/feed\');$(\'feed\').innerHTML=r.posts.length?r.posts.map(socialPostCard).join(\'\'):\'<div class="empty">Ainda não há publicações da comunidade. Sê a primeira pessoa a partilhar algo!</div>\'}\n  catch(e){$(\'feed\').innerHTML=\'<div class="empty">\'+esc(e.message)+\'</div>\'}\n}\nasync function setSocialReaction(id,reaction){try{await socialRequest(\'/api/social/reaction\',\'POST\',{post_id:id,reaction});await loadSocialFeed();refreshNotificationBadges()}catch(e){toast(e.message)}}\nfunction toggleSocialReactionPicker(id){const picker=$(\'reaction-picker-\'+id);if(picker)picker.style.display=picker.style.display===\'none\'?\'flex\':\'none\'}\nasync function socialComment(id){const input=$(\'socialComment-\'+id);if(!input)return;const text=input.value.trim();if(!text)return;input.disabled=true;try{await socialRequest(\'/api/social/comment\',\'POST\',{post_id:id,text});await loadSocialFeed();const box=$(\'comments-social-\'+id);if(box)box.style.display=\'block\';const freshInput=$(\'socialComment-\'+id);if(freshInput)freshInput.focus();toast(\'Comentário publicado.\');refreshNotificationBadges()}catch(e){toast(e.message)}finally{const freshInput=$(\'socialComment-\'+id);if(freshInput)freshInput.disabled=false}}\nlet activeChatId=null;\nasync function viewUserProfile(id){\n  try{\n    const r=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(id));\n    const p=r.profile;\n    $(\'publicName\').textContent=p.name;\n    $(\'publicBio\').textContent=p.bio||(p.info_visible?\'Ainda não adicionou uma biografia.\':\'Informações pessoais privadas.\');\n    $(\'publicCity\').textContent=p.city||(p.info_visible?\'Localização não indicada\':\'Privado\');\n    const presenceEl=$(\'publicPresence\');if(presenceEl){presenceEl.innerHTML=p.online?\'<span class="presence-dot online"></span>Online\':\'<span class="presence-dot"></span>Offline\'}\n    $(\'publicFriends\').textContent=p.friend_count||0;\n    $(\'publicAvatar\').innerHTML=p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase());\n    $(\'publicCover\').style.backgroundImage=p.cover?`url("${p.cover}")`:\'\';\n    $(\'publicActions\').innerHTML=p.is_me?\'<button class="primary" onclick="go(\\\'profile\\\')">Editar o meu perfil</button>\':(p.is_friend?`<button class="primary" onclick="openChat(${p.id},${jsString(p.name)})">✉ Enviar SMS</button>`:\'<span class="small">Adiciona esta pessoa para poderes conversar.</span>\');\n    $(\'publicPosts\').innerHTML=p.posts.length?p.posts.map(post=>`<article class="post profilePost"><p class="posttext">${esc(post.text||\'\')}</p>${post.image?`<img class="postimg" src="${post.image}" alt="Publicação">`:\'\'}<div class="postactions"><span>♡ ${post.likes} Curtidas</span><span>▢ ${post.comments} Comentários</span><span>${esc(post.time)}</span></div></article>`).join(\'\'):\'<div class="empty">Este utilizador ainda não tem publicações.</div>\';\n    go(\'publicProfile\');\n  }catch(e){toast(e.message)}\n}\nasync function loadChats(){\n  try{\n    const r=await socialRequest(\'/api/social/chats\');\n    $(\'chatList\').innerHTML=r.chats.length?r.chats.map(c=>`<button class="chatRow" onclick="openChat(${c.id},${jsString(c.name)})"><span class="avatar ${c.online?\'is-online\':\'\'}">${c.avatar?`<img class="chatAvatarPhoto" src="${c.avatar}" alt="">`:esc(c.name.slice(0,1).toUpperCase())}</span><span class="chatRow-main"><span class="chatRow-name"><b>${esc(c.name)}</b><small class="chatRow-time">${esc(c.time_label||\'\')}</small></span><span class="chatRow-preview">${esc(c.last_message||\'Nova conversa\')}</span></span><span class="chatRow-end">${c.unread?`<span class="chat-unread">${c.unread}</span>`:\'\'}</span></button>`).join(\'\'):\'<div class="empty">Ainda não tens conversas. Abre o perfil de um amigo e toca em SMS para começar.</div>\';\n  }catch(e){$(\'chatList\').innerHTML=`<div class="empty">${esc(e.message)}</div>`}\n}\nlet chatRefreshTimer=null;\nasync function openChat(id,name){\n  activeChatId=id;\n  go(\'messages\',document.querySelector(\'.navbtn[aria-label="Conversas"]\'));\n  $(\'chatList\').style.display=\'none\';$(\'chatThread\').style.display=\'block\';$(\'chatTitle\').textContent=name||\'Conversa\';\n  const avatar=$(\'chatAvatar\');if(avatar)avatar.textContent=(name||\'Z\').slice(0,1).toUpperCase();\n  if(chatRefreshTimer)clearInterval(chatRefreshTimer);\n  await refreshMessages();await refreshChatPresence();\n  chatRefreshTimer=setInterval(()=>{if(activeChatId&&document.visibilityState===\'visible\'){refreshMessages(true);refreshChatPresence()}},4000);\n}\nasync function refreshChatPresence(){if(!activeChatId)return;try{const r=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(activeChatId));const p=r.profile;const el=$(\'chatPresence\');if(el)el.innerHTML=p.online?\'<span class="presence-dot online"></span>Online\':\'<span class="presence-dot"></span>Offline\';const avatar=$(\'chatAvatar\');if(avatar)avatar.innerHTML=p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase())}catch(e){const el=$(\'chatPresence\');if(el)el.textContent=\'Estado indisponível\'}}\nfunction toggleMessageEmojiPicker(){const picker=$(\'messageEmojiPicker\');if(picker)picker.style.display=picker.style.display===\'none\'?\'flex\':\'none\'}\nfunction insertMessageEmoji(emoji=\'😊\'){const input=$(\'messageInput\');if(!input)return;const start=input.selectionStart??input.value.length,end=input.selectionEnd??input.value.length;input.value=input.value.slice(0,start)+emoji+input.value.slice(end);const pos=start+emoji.length;input.setSelectionRange(pos,pos);input.focus();const picker=$(\'messageEmojiPicker\');if(picker)picker.style.display=\'none\'}\nfunction previewMessageImage(){const file=$(\'messageImage\').files[0];$(\'messageImagePreview\').textContent=file?\'Fotografia selecionada: \'+file.name:\'\'}\nasync function refreshMessages(silent=false){\n  if(!activeChatId)return;\n  try{\n    const r=await socialRequest(\'/api/social/messages?user_id=\'+encodeURIComponent(activeChatId));\n    $(\'chatTitle\').textContent=r.user.name;\n    $(\'messageList\').innerHTML=r.messages.length?r.messages.map(m=>`<div class="bubble ${m.mine?\'mine\':\'\'}">${m.image?`<img class="message-photo" src="${m.image}" alt="Fotografia enviada">`:\'\'}${m.body?`<div>${esc(m.body)}</div>`:\'\'}<small>${esc(m.time)}</small>${m.mine?`<span class="message-status">${m.read_at?\'Visualizada\':\'Enviada\'}</span>`:\'\'}</div>`).join(\'\'):\'<div class="empty">Esta conversa começou agora. Envia a primeira mensagem!</div>\';\n    $(\'messageList\').scrollTop=$(\'messageList\').scrollHeight;\n    if(!silent)await loadChats();\n  }catch(e){if(!silent){toast(e.message);closeChat()}}\n}\nasync function sendDirectMessage(){\n  const input=$(\'messageInput\'),text=input.value.trim(),file=$(\'messageImage\').files[0];if((!text&&!file)||!activeChatId)return;\n  input.disabled=true;\n  try{const image=await fileData(file);await socialRequest(\'/api/social/messages\',\'POST\',{user_id:activeChatId,text,image});input.value=\'\';$(\'messageImage\').value=\'\';$(\'messageImagePreview\').textContent=\'\';await refreshMessages();await loadChats()}\n  catch(e){toast(e.message)}finally{input.disabled=false;input.focus()}\n}\nfunction closeChat(){activeChatId=null;window.activeChatId=null;if(chatRefreshTimer){clearInterval(chatRefreshTimer);chatRefreshTimer=null}$(\'chatThread\').style.display=\'none\';$(\'chatList\').style.display=\'block\';loadChats()}\n\nasync function searchPeople(){const q=$(\'peopleSearch\').value.trim();if(!q){$(\'peopleResults\').className=\'empty\';$(\'peopleResults\').textContent=\'Escreve para encontrar pessoas na ZYRA.\';return}try{const r=await socialRequest(\'/api/social/users?q=\'+encodeURIComponent(q));$(\'peopleResults\').className=r.users.length?\'\':\'empty\';$(\'peopleResults\').innerHTML=r.users.length?r.users.map(u=>`<div class="rowline"><button class="people-result-avatar" onclick="viewUserProfile(${u.id})" aria-label="Abrir perfil de ${esc(u.name)}">${u.avatar?`<img src="${u.avatar}" alt="">`:esc(u.name.slice(0,1).toUpperCase())}</button><span style="flex:1;min-width:0"><button class="nameLink" onclick="viewUserProfile(${u.id})">${esc(u.name)}</button><small class="small" style="display:block"><span class="presence-dot ${u.online?\'online\':\'\'}"></span>${u.online?\'Online\':\'Offline\'}</small></span>${u.is_friend?`<button class="miniAction" onclick="openChat(${u.id},${jsString(u.name)})">SMS</button>`:u.received_status===\'pending\'?\'<b class="small">Pedido recebido</b>\':u.sent_status===\'pending\'?\'<b class="small">Pedido enviado</b>\':`<button class="primary" onclick="sendFriendRequest(${u.id})">Adicionar</button>`}<button class="miniAction" onclick="viewUserProfile(${u.id})">Ver perfil</button></div>`).join(\'\'):\'Nenhuma conta encontrada.\'}catch(e){$(\'peopleResults\').textContent=e.message}}\nasync function sendFriendRequest(id){try{const r=await socialRequest(\'/api/social/friend-request\',\'POST\',{user_id:id});toast(r.accepted?\'Pedido aceite. Agora são amigos!\':\'Pedido de amizade enviado.\');searchPeople();loadFriends();refreshNotificationBadges()}catch(e){toast(e.message)}}\nasync function loadFriends(){try{const r=await socialRequest(\'/api/social/friends\');$(\'friendRequests\').className=r.requests.length?\'\':\'empty\';$(\'friendRequests\').innerHTML=r.requests.length?r.requests.map(u=>`<div class="rowline"><span style="flex:1"><b>${esc(u.name)}</b><small class="small" style="display:block">Pedido de amizade</small></span><button class="primary" onclick="respondFriend(${u.id},true)">Aceitar</button><button onclick="respondFriend(${u.id},false)">Recusar</button></div>`).join(\'\'):\'Não tens pedidos pendentes.\';$(\'friendList\').className=r.friends.length?\'\':\'empty\';$(\'friendList\').innerHTML=r.friends.length?r.friends.map(u=>`<div class="rowline"><button class="avatar avatarTap" onclick="viewUserProfile(${u.id})">${esc(u.name.slice(0,1).toUpperCase())}</button><span style="flex:1;min-width:0"><button class="nameLink" onclick="viewUserProfile(${u.id})">${esc(u.name)}</button><small class="small" style="display:block">Na comunidade ZYRA</small></span><button class="miniAction" onclick="viewUserProfile(${u.id})">Perfil</button><button class="primary" onclick="openChat(${u.id},${jsString(u.name)})">SMS</button></div>`).join(\'\'):\'Ainda não tens amigos. Pesquisa pessoas para começar.\'}catch(e){$(\'friendRequests\').textContent=e.message;$(\'friendList\').textContent=e.message}}\nasync function respondFriend(id,accept){try{await socialRequest(\'/api/social/respond\',\'POST\',{request_id:id,accept});toast(accept?\'Pedido aceite!\':\'Pedido recusado.\');loadFriends();loadNotifications()}catch(e){toast(e.message)}}\n\nfunction persist(){\n  try{localStorage.setItem(storeKey,JSON.stringify(data))}catch(e){toast(\'Armazenamento local cheio.\')}\n  const payload={...data,preferences:prefs||{}};\n  fetch(\'/api/state\',{method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify(payload)})\n    .then(r=>{if(!r.ok)throw new Error(\'Falha ao guardar na base de dados\')})\n    .catch(()=>toast(\'Não foi possível sincronizar com a base de dados. Verifica se o servidor está ligado.\'));\n}function go(id,el){document.querySelectorAll(\'.screen\').forEach(s=>s.classList.toggle(\'active\',s.id===id));document.querySelectorAll(\'.tab,.navbtn,.zyraMini\').forEach(x=>x.classList.remove(\'active\'));if(el)el.classList.add(\'active\');window.scrollTo({top:0,behavior:\'smooth\'});if(id===\'profile\'){renderProfile();}if(id===\'saved\')renderSaved();if(id===\'friends\')loadFriends();if(id===\'messages\'&&!activeChatId)loadChats();if(id===\'home\')loadSocialFeed();if(id===\'alerts\')loadNotifications()}\nfunction openCreate(){ $(\'createModal\').classList.add(\'show\') }function openStoryCreate(){$(\'storyModal\').classList.add(\'show\')}function closeModal(id){$(id).classList.remove(\'show\')}\nfunction toast(msg){const t=$(\'toast\');t.textContent=msg;t.style.display=\'block\';clearTimeout(window.toastTimer);window.toastTimer=setTimeout(()=>t.style.display=\'none\',2600)}\nfunction fileData(file){return new Promise((resolve,reject)=>{if(!file){resolve(\'\');return}const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=reject;r.readAsDataURL(file)})}\nfunction avatarHTML(name){return data.avatar?\'<div class="avatar"><img src="\'+data.avatar+\'"></div>\':\'<div class="avatar">\'+(name||\'C\').slice(0,1).toUpperCase()+\'</div>\'}\nfunction postCard(p){const own=p.owner===\'me\';const saved=data.saved.includes(p.id);return `<article class="post" data-id="${p.id}"><div class="posthead">${own?avatarHTML(data.name):\'<div class="avatar">\'+p.name.slice(0,1)+\'</div>\'}<div class="meta"><b>${esc(own?data.name:p.name)}</b><div class="muted">${esc(p.time||\'Agora\')} · 🌐 Público</div></div><button class="dots" onclick="postMenu(\'${p.id}\')">•••</button></div><p class="posttext">${esc(p.text||\'\')}</p>${p.image?\'<img class="postimg" src="\'+p.image+\'">\':\'<div class="postplaceholder">ZYRA · PARTILHA A TUA CRIATIVIDADE</div>\'}<div class="postactions"><button class="${liked.has(p.id)?\'on\':\'\'}" onclick="likePost(\'${p.id}\',this)">♡ ${p.likes||0} Curtir</button><button onclick="toggleComments(\'${p.id}\')">▢ Comentar</button><button onclick="sharePost(\'${p.id}\')">↗ Partilhar</button><button class="${saved?\'on\':\'\'}" onclick="savePost(\'${p.id}\')">${saved?\'★ Guardado\':\'☆ Guardar\'}</button></div><div class="comments" id="comments-${p.id}" style="display:none">${(p.comments||[]).map(c=>\'<div class="commentline"><b>\'+esc(c.name)+\':</b> \'+esc(c.text)+\'</div>\').join(\'\')}<div class="commentform"><input id="commentInput-${p.id}" placeholder="Escreve um comentário..."><button onclick="addComment(\'${p.id}\')">Enviar</button></div></div></article>`}\nfunction allPosts(){return [...data.posts,...defaults]}\nfunction renderFeed(){loadSocialFeed()}\nasync function publish(){const text=$(\'postText\').value.trim(),file=$(\'postFile\').files[0];if(!text&&!file){toast(\'Escreve algo ou escolhe uma imagem.\');return}try{const img=await fileData(file);await socialRequest(\'/api/social/posts\',\'POST\',{text,image:img});$(\'postText\').value=\'\';$(\'postFile\').value=\'\';closeModal(\'createModal\');go(\'home\');await loadSocialFeed();toast(\'Publicação partilhada com a comunidade ZYRA.\')}catch(e){toast(e.message)}}\nfunction likePost(id,btn){if(liked.has(id))liked.delete(id);else liked.add(id);const p=allPosts().find(x=>x.id===id);if(p){p.likes=Math.max(0,(p.likes||0)+(liked.has(id)?1:-1));persist()}renderFeed()}\nfunction toggleComments(id){const key=String(id);const c=$(key.startsWith(\'comments-\')?key:\'comments-\'+key);if(c)c.style.display=c.style.display===\'none\'?\'block\':\'none\'}\nfunction addComment(id){const input=$(\'commentInput-\'+id),v=input.value.trim();if(!v)return;const p=data.posts.find(x=>x.id===id)||defaults.find(x=>x.id===id);if(!p.comments)p.comments=[];p.comments.push({name:data.name,text:v});persist();renderFeed();$(\'comments-\'+id).style.display=\'block\'}\nfunction savePost(id){data.saved.includes(id)?data.saved=data.saved.filter(x=>x!==id):data.saved.push(id);persist();renderFeed();toast(\'Lista de publicações guardadas atualizada.\')}\nfunction renderSaved(){const items=data.saved.map(id=>allPosts().find(p=>p.id===id)).filter(Boolean);$(\'savedPosts\').className=items.length?\'\':\'empty\';$(\'savedPosts\').innerHTML=items.length?items.map(postCard).join(\'\'):\'As publicações que guardares aparecerão aqui.\'}\nfunction sharePost(id){const p=allPosts().find(x=>x.id===id);if(navigator.share)navigator.share({title:\'ZYRA\',text:p?.text||\'Vê esta publicação na ZYRA\'}).catch(()=>{});else toast(\'Partilha disponível quando a aplicação estiver online.\')}\nasync function postMenu(id){const p=data.posts.find(x=>x.id===id);if(!p){toast(\'Esta publicação pertence ao conteúdo de demonstração.\');return}if(await zyraConfirm(\'Apagar publicação\',\'Tens a certeza de que queres apagar esta publicação? Esta ação não pode ser desfeita.\',\'Apagar\',true)){data.posts=data.posts.filter(x=>x.id!==id);persist();renderFeed();toast(\'Publicação apagada.\')}}\nfunction addStory(){const text=$(\'storyText\').value.trim(),file=$(\'storyFile\').files[0];if(!text&&!file){toast(\'Escreve algo ou escolhe uma imagem.\');return}fileData(file).then(img=>{data.stories.unshift({text,image:img});persist();renderStories();closeModal(\'storyModal\');$(\'storyText\').value=\'\';$(\'storyFile\').value=\'\';toast(\'História adicionada neste dispositivo.\')})}\nfunction renderStories(){const base=[{text:\'Adicionar história\',add:true},...data.stories.map((s,i)=>({...s,label:data.name+\' · \'+(i+1)})),{text:\'Caiper Tugano\',label:\'Caiper Tugano\'}, {text:\'Oportunidades\',label:\'Oportunidades\'}, {text:\'Yuna\',label:\'Yuna\'}];$(\'stories\').innerHTML=base.map((s,i)=>`<div class="story" ${s.image?\'style="background-image:url(\'+s.image+\') !important"\':\'\'} onclick="${s.add?\'openStoryCreate()\':"viewStory("+JSON.stringify(s.text||s.label)+")"}"><span class="count">${s.add?\'＋\':i}</span><strong>${esc(s.label||s.text)}</strong></div>`).join(\'\')}\nfunction viewStory(t){$(\'storyViewer\').textContent=t;$(\'viewModal\').classList.add(\'show\')}\nfunction editProfile(){$(\'editName\').value=data.name;$(\'editBio\').value=data.bio;$(\'editCity\').value=data.city;$(\'editModal\').classList.add(\'show\')}\nasync function cancelProfileEdit(){const changed=$(\'editName\').value!==data.name||$(\'editBio\').value!==data.bio||$(\'editCity\').value!==data.city||$(\'editAvatar\').files.length||$(\'editCover\').files.length;if(changed&&!await zyraConfirm(\'Descartar alterações\',\'Tens alterações por guardar no perfil. Queres descartá-las?\',\'Descartar\',true))return;$(\'editAvatar\').value=\'\';$(\'editCover\').value=\'\';closeModal(\'editModal\')}\nasync function saveProfile(){\n  const name=$(\'editName\').value.trim();\n  if(!name||name.length<2||name.length>60){toast(\'O nome deve ter entre 2 e 60 caracteres.\');return}\n  try{\n    const [a,c]=await Promise.all([fileData($(\'editAvatar\').files[0]),fileData($(\'editCover\').files[0])]);\n    const previous={...data};\n    data.name=name;data.bio=$(\'editBio\').value.trim();data.city=$(\'editCity\').value.trim();\n    if(a)data.avatar=a;if(c)data.cover=c;\n    const payload={...data,preferences:prefs||{}};\n    const response=await fetch(\'/api/state\',{method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify(payload)});\n    const result=await response.json().catch(()=>({}));\n    if(!response.ok)throw new Error(result.error||\'Não foi possível guardar o perfil.\');\n    if(currentUser)currentUser.name=name;\n    persist();updateProfile();await renderProfile();\n    $(\'editAvatar\').value=\'\';$(\'editCover\').value=\'\';closeModal(\'editModal\');\n    toast(\'Perfil atualizado e sincronizado com a conta.\');\n  }catch(e){toast(e.message||\'Erro ao guardar o perfil.\');}\n}\nfunction updateProfile(){\n  $(\'profileName\').textContent=data.name;$(\'bioText\').textContent=data.bio||\'Ainda não adicionaste uma biografia.\';\n  $(\'profileCity\').textContent=data.city?\'📍 \'+data.city:\'📍 Localização não indicada\';\n  $(\'profileAccountLabel\').textContent=currentUser?.id?\'Membro ZYRA #\'+currentUser.id:\'Membro ZYRA\';\n  $(\'menuName\').textContent=data.name;\n  $(\'profileAvatar\').innerHTML=data.avatar?\'<img src="\'+data.avatar+\'" alt="Fotografia do perfil">\':esc(data.name.slice(0,1).toUpperCase());\n  $(\'miniAvatar\').innerHTML=data.avatar?\'<img src="\'+data.avatar+\'" alt="">\':esc(data.name.slice(0,1).toUpperCase());\n  $(\'menuAvatar\').innerHTML=data.avatar?\'<img src="\'+data.avatar+\'" alt="">\':esc(data.name.slice(0,1).toUpperCase());\n  $(\'profileCover\').style.backgroundImage=data.cover?\'url("\'+data.cover+\'")\':\'\';\n  const aud={public:\'Público\',friends:\'Amigos\',private:\'Só eu\'};\n  $(\'profileAudienceLabel\').textContent=aud[prefs.audience]||\'Público\';$(\'profileFriendRequestsLabel\').textContent=prefs.friendRequests?\'Ativos\':\'Desativados\';\n  if($(\'profileEmail\'))$(\'profileEmail\').textContent=currentUser?.email||\'E-mail não disponível\';\n  if($(\'profileAccountId\'))$(\'profileAccountId\').textContent=currentUser?.id||\'—\';\n  if($(\'profileVisibility\'))$(\'profileVisibility\').textContent=aud[prefs.profileInfoAudience]||\'Público\';\n}\nlet activeProfileFilter=\'all\';\nasync function renderProfile(){\n  if(!currentUser)return;\n  try{\n    const r=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(currentUser.id));const p=r.profile;\n    const socialPosts=p.posts||[];let loops=p.loops||[];const legacyPosts=(data.posts||[]).filter(post=>post.owner===\'me\');\n    const all=socialPosts.map(post=>({...post,owner_id:currentUser.id,name:p.name,avatar:p.avatar}));\n    let visible=all;\n    if(activeProfileFilter===\'photo\')visible=all.filter(post=>!!post.image);\n    const total=socialPosts.length+legacyPosts.length;\n    $(\'profileFriendCount\').textContent=p.friend_count||0;$(\'profilePostCount\').textContent=total;\n    const totalReactions=all.reduce((n,post)=>n+Object.values(post.reaction_counts||{}).reduce((a,v)=>a+(Number(v)||0),0),0);\n    const stat=$(\'profileEngagementCount\');if(stat)stat.textContent=totalReactions;const loopStat=$(\'profileLoopCount\');if(loopStat)loopStat.textContent=loops.length;\n    const legacyVisible=activeProfileFilter===\'all\'?legacyPosts:activeProfileFilter===\'photo\'?legacyPosts.filter(post=>!!post.image):[];\n    let html=\'\';\n    if(activeProfileFilter===\'loop\'){\n      const loopResult=await socialRequest(\'/api/social/loops?user_id=\'+encodeURIComponent(currentUser.id));loops=loopResult.loops||[];\n      html=loops.map(renderLoopCard).join(\'\');\n      $(\'profilePosts\').className=html?\'\':\'empty\';$(\'profilePosts\').innerHTML=html||\'Ainda não tens Loops. Toca em “Criar Loop” para publicar o teu primeiro vídeo.\';\n      return;\n    }\n    html=visible.map(socialPostCard).join(\'\')+legacyVisible.map(postCard).join(\'\');\n    $(\'profilePosts\').className=html?\'\':\'empty\';$(\'profilePosts\').innerHTML=html||(activeProfileFilter===\'photo\'?\'Ainda não tens fotografias publicadas.\':\'As tuas publicações aparecerão aqui.\');\n  }catch(e){$(\'profilePosts\').className=\'empty\';$(\'profilePosts\').textContent=e.message}\n}\nfunction renderLoopCard(loop){\n  const safeVideo=String(loop.video_data||\'\');\n  return `<article class="loop-card" data-loop-id="${loop.id}"><div class="loop-loading" id="loop-loading-${loop.id}"><span class="loop-spinner"></span><span>A carregar Loop...</span></div><video controls playsinline preload="metadata" src="${safeVideo}" onloadedmetadata="document.getElementById(\'loop-loading-${loop.id}\')?.remove()" onwaiting="document.getElementById(\'loop-loading-${loop.id}\')?.classList.remove(\'hidden\')" onerror="document.getElementById(\'loop-loading-${loop.id}\')?.innerHTML=\'Não foi possível carregar este vídeo.\'"></video>${loop.caption?`<div class="loop-caption">${esc(loop.caption)}</div>`:\'\'}<div class="loop-meta"><span>▶ Loop · ${esc(loop.time||\'\')}</span><button class="miniAction" onclick="deleteLoop(${loop.id})">Apagar</button></div></article>`;\n}\nfunction openLoopPicker(){const el=$(\'loopFileInput\');if(el)el.click()}\nasync function uploadLoop(input){\n  const file=input.files&&input.files[0];if(!file)return;\n  const allowed=[\'video/mp4\',\'video/webm\',\'video/quicktime\'];\n  if(!allowed.includes(file.type)){toast(\'Escolhe um vídeo MP4, WebM ou MOV.\');input.value=\'\';return}\n  if(file.size>9*1024*1024){toast(\'O vídeo deve ter no máximo 9 MB nesta versão.\');input.value=\'\';return}\n  const status=document.createElement(\'div\');status.className=\'loop-upload-status\';status.id=\'loopUploadStatus\';status.textContent=\'A preparar o vídeo...\';$(\'profilePosts\').prepend(status);\n  try{\n    const video=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onprogress=e=>{if(e.lengthComputable)status.textContent=\'A preparar vídeo: \'+Math.round(e.loaded/e.total*100)+\'%\'};reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(new Error(\'Falha ao ler o vídeo.\'));reader.readAsDataURL(file)});\n    const caption=prompt(\'Escreve uma descrição para o teu Loop (opcional):\')||\'\';status.textContent=\'A enviar e guardar o Loop...\';\n    await socialRequest(\'/api/social/loops\',\'POST\',{video,caption,mime_type:file.type});\n    activeProfileFilter=\'loop\';document.querySelectorAll(\'[data-profile-filter]\').forEach(el=>el.classList.toggle(\'active\',el.dataset.profileFilter===\'loop\'));await renderProfile();toast(\'Loop publicado no teu perfil.\');\n  }catch(e){status.textContent=e.message;toast(e.message)}finally{input.value=\'\'}\n}\nasync function deleteLoop(id){if(!await zyraConfirm(\'Apagar Loop\',\'Queres apagar este vídeo do teu perfil?\', \'Apagar\', true))return;try{await socialRequest(\'/api/social/loops/delete\',\'POST\',{loop_id:id});await renderProfile();toast(\'Loop apagado.\')}catch(e){toast(e.message)}}\nfunction profileFilter(f,button){activeProfileFilter=f;document.querySelectorAll(\'[data-profile-filter]\').forEach(el=>el.classList.toggle(\'active\',el===button));renderProfile()}\nasync function searchAll(){const q=$(\'searchInput\').value.trim();if(!q){$(\'searchResults\').className=\'empty\';$(\'searchResults\').textContent=\'Pesquisa pessoas e publicações da comunidade ZYRA.\';return}try{const r=await socialRequest(\'/api/social/users?q=\'+encodeURIComponent(q));const users=r.users.map(u=>`<div class="rowline"><button class="people-result-avatar" onclick="viewUserProfile(${u.id})">${u.avatar?`<img src="${u.avatar}" alt="">`:esc(u.name.slice(0,1).toUpperCase())}</button><span style="flex:1;min-width:0"><button class="nameLink" onclick="viewUserProfile(${u.id})">${esc(u.name)}</button><small class="small" style="display:block">Na comunidade ZYRA</small></span><button class="miniAction" onclick="viewUserProfile(${u.id})">Ver perfil</button>${u.is_friend?`<button class="primary" onclick="openChat(${u.id},${jsString(u.name)})">SMS</button>`:\'\'}</div>`).join(\'\');const feed=await socialRequest(\'/api/social/feed\');const posts=feed.posts.filter(p=>(p.text+\' \'+p.name).toLowerCase().includes(q.toLowerCase())).map(socialPostCard).join(\'\');$(\'searchResults\').className=(users||posts)?\'\':\'empty\';$(\'searchResults\').innerHTML=(users?\'<b> Pessoas</b>\'+users:\'\')+(posts?\'<b> Publicações</b>\'+posts:\'\')||\'Nenhum resultado encontrado.\'}catch(e){$(\'searchResults\').textContent=e.message}}\nfunction shareProfile(){toast(\'Perfil pronto para partilhar quando estiver online.\')}\nfunction demoChat(){const v=prompt(\'Escreve uma mensagem de teste:\');if(v) {$(\'chatList\').className=\'card\';$(\'chatList\').textContent=data.name+\': \'+v+\' · Mensagem guardada apenas nesta demonstração.\'}}\nfunction esc(s){return String(s??\'\').replace(/[&<>"\']/g,c=>({\'&\':\'&amp;\',\'<\':\'&lt;\',\'>\':\'&gt;\',\'"\':\'&quot;\',"\'":\'&#39;\'}[c]))}\nfunction jsString(s){return JSON.stringify(String(s??\'\')).replace(/&/g,\'&amp;\').replace(/</g,\'&lt;\').replace(/>/g,\'&gt;\').replace(/"/g,\'&quot;\').replace(/\'/g,\'&#39;\')}\n\nconst prefKey=\'zyra_preferences_v1\';\nlet prefs={dark:true,notifications:true,autoplay:false,dataSaver:false,language:\'pt\',audience:\'public\',profileInfoAudience:\'public\',friendRequests:true};\ntry{prefs={...prefs,...JSON.parse(localStorage.getItem(prefKey)||\'{}\')}}catch(e){}\nfunction savePreference(key,value){\n  prefs[key]=value;\n  try{localStorage.setItem(prefKey,JSON.stringify(prefs))}catch(e){}\n  persist();\n  if(key===\'dark\') document.body.classList.toggle(\'zyra-light\',!value);\n  if(key===\'language\') document.documentElement.lang=value;\n  const aud={public:\'Público\',friends:\'Amigos\',private:\'Só eu\'};if($(\'profileAudienceLabel\'))$(\'profileAudienceLabel\').textContent=aud[prefs.audience]||\'Público\';if($(\'profileFriendRequestsLabel\'))$(\'profileFriendRequestsLabel\').textContent=prefs.friendRequests?\'Ativos\':\'Desativados\';if($(\'profileVisibility\'))$(\'profileVisibility\').textContent=aud[prefs.audience]||\'Público\';\n  toast(\'Preferência guardada neste dispositivo.\');\n}\nfunction loadPreferences(){\n  const ids={dark:\'prefDark\',notifications:\'prefNotifications\',autoplay:\'prefAutoplay\',dataSaver:\'prefDataSaver\',friendRequests:\'prefFriendRequests\'};\n  Object.entries(ids).forEach(([key,id])=>{const el=$(id);if(el)el.checked=!!prefs[key]});\n  [\'language\',\'audience\',\'profileInfoAudience\'].forEach(key=>{const el=$(\'pref\'+key[0].toUpperCase()+key.slice(1));if(el)el.value=prefs[key]});\n  document.body.classList.toggle(\'zyra-light\',!prefs.dark);\n  const aud={public:\'Público\',friends:\'Amigos\',private:\'Só eu\'};if($(\'profileAudienceLabel\'))$(\'profileAudienceLabel\').textContent=aud[prefs.audience]||\'Público\';if($(\'profileFriendRequestsLabel\'))$(\'profileFriendRequestsLabel\').textContent=prefs.friendRequests?\'Ativos\':\'Desativados\';\n  document.documentElement.lang=prefs.language||\'pt\';\n}\nfunction showSettingInfo(title,message){\n  alert(title+\'\\\\n\\\\n\'+message);\n}\nfunction exportData(){\n  const payload={exportedAt:new Date().toISOString(),profile:{name:data.name,bio:data.bio,city:data.city},posts:data.posts,stories:data.stories,saved:data.saved,preferences:prefs};\n  const blob=new Blob([JSON.stringify(payload,null,2)],{type:\'application/json\'});\n  const url=URL.createObjectURL(blob);const a=document.createElement(\'a\');a.href=url;a.download=\'zyra-meus-dados.json\';a.click();URL.revokeObjectURL(url);\n  toast(\'Exportação dos dados locais iniciada.\');\n}\n\nasync function clearLocalData(){\n  if(!await zyraConfirm(\'Apagar dados deste dispositivo\',\'Esta ação vai limpar as publicações, histórias guardadas localmente e preferências desta conta neste dispositivo. Não pode ser desfeita. Queres continuar?\',\'Apagar dados\',true))return;\n  localStorage.removeItem(storeKey);localStorage.removeItem(prefKey);\n  data={name:currentUser?.name||\'Utilizador\',bio:\'Criar, não só pensar.\',city:\'Luanda\',avatar:\'\',cover:\'\',posts:[],saved:[],stories:[]};\n  prefs={dark:true,notifications:true,autoplay:false,dataSaver:false,language:\'pt\',audience:\'public\',friendRequests:true};\n  updateProfile();renderFeed();renderStories();loadPreferences();renderProfile();renderSaved();loadFriends();\n  persist();\n  toast(\'Dados locais reiniciados.\');\n}\n\nfunction toggleAuthMode(){setAuthMode(authMode===\'login\'?\'register\':\'login\');}\nasync function submitAuth(event){\n  event.preventDefault();\n  const button=$(\'authSubmit\');\n  const payload={email:$(\'authEmail\').value.trim(),password:$(\'authPassword\').value};\n  if(authMode===\'register\')payload.name=$(\'authName\').value.trim();\n  button.disabled=true;button.textContent=\'Aguarda...\';$(\'authError\').textContent=\'\';\n  try{\n    const response=await fetch(authMode===\'login\'?\'/api/login\':\'/api/register\',{\n      method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify(payload)\n    });\n    const result=await response.json();\n    if(!response.ok)throw new Error(result.error||\'Não foi possível autenticar.\');\n    await enterZYRA(result.user);\n  }catch(error){\n    console.error(\'ZYRA autenticação:\',error);\n    $(\'authError\').textContent=(error instanceof TypeError || (error.message||\'\').includes(\'fetch\'))\n      ? \'Não foi possível contactar o Python. Volta ao Pydroid 3, executa este ficheiro e mantém o servidor ligado.\'\n      : (error.message||\'Erro de ligação.\');\n  }\n  finally{button.disabled=false;button.textContent=authMode===\'login\'?\'Entrar\':\'Criar conta\'}\n}\nasync function enterZYRA(user){\n  currentUser=user;\n  storeKey=\'zyra_local_v2_\'+user.id;\n  const response=await fetch(\'/api/state\',{credentials:\'same-origin\'});\n  if(!response.ok)throw new Error(\'A conta foi autenticada, mas não foi possível carregar os dados.\');\n  const result=await response.json();\n  data={...data,...result.data};\n  if(result.data.preferences)prefs={...prefs,...result.data.preferences};\n  data.name=user.name||data.name;\n  $(\'zyraApp\').classList.add(\'authenticated\');\n  $(\'authScreen\').style.display=\'none\';\n  updateProfile();renderFeed();renderStories();loadPreferences();renderProfile();renderSaved();loadFriends();loadZYRAGroups();loadChats();loadNotifications();openZYRAAdmin().catch(()=>{});startZYRABackgroundUpdates();\n  toast(\'Sessão iniciada. Bem-vindo à ZYRA!\');\n}\n\nfunction setAuthMode(mode){\n  authMode=mode;\n  $(\'authTitle\').textContent=mode===\'login\'?\'Bem-vindo à ZYRA\':\'Cria a tua conta ZYRA\';\n  $(\'authSubtitle\').textContent=mode===\'login\'?\'Entra na tua conta para continuar.\':\'Junta-te à comunidade ZYRA.\';\n  $(\'authName\').style.display=mode===\'register\'?\'block\':\'none\';\n  $(\'authName\').required=mode===\'register\';\n  $(\'authPassword\').autocomplete=mode===\'login\'?\'current-password\':\'new-password\';\n  $(\'authSubmit\').textContent=mode===\'login\'?\'Entrar\':\'Criar conta\';\n  $(\'authSwitch\').textContent=mode===\'login\'?\'Ainda não tens conta? Criar conta\':\'Já tens conta? Iniciar sessão\';\n  $(\'authError\').textContent=\'\';\n}\nasync function switchAccountMode(mode){\n  if(currentUser && !await zyraConfirm(\'Mudar de conta\',\'Vais terminar a sessão atual para \'+(mode===\'register\'?\'criar uma nova conta\':\'entrar noutra conta\')+\'. Queres continuar?\',\'Continuar\',false))return;\n  try{await fetch(\'/api/logout\',{method:\'POST\',credentials:\'same-origin\'})}catch(e){}\n  currentUser=null;\n  $(\'zyraApp\').classList.remove(\'authenticated\');\n  $(\'authScreen\').style.display=\'flex\';\n  $(\'authEmail\').value=\'\';$(\'authPassword\').value=\'\';$(\'authName\').value=\'\';\n  setAuthMode(mode);\n  window.scrollTo({top:0,behavior:\'smooth\'});\n}\nfunction showAccountProtection(){\n  alert(\'PROTEÇÃO DA CONTA ZYRA\\\\n\\\\n• As palavras-passe são guardadas como hash com salt, não em texto simples.\\\\n• A sessão usa um token guardado como hash na base de dados.\\\\n• Podes terminar a sessão nas configurações.\\\\n• Esta versão funciona localmente no teu telemóvel. Antes de abrir ao público, ainda será necessário alojamento online, HTTPS, recuperação de conta e medidas adicionais de segurança.\');\n}\nfunction showIndividualAccount(){\n  const id=currentUser&&currentUser.id?currentUser.id:\'—\';\n  const email=currentUser&&currentUser.email?currentUser.email:\'—\';\n  alert(\'A TUA CONTA ZYRA\\\\n\\\\nNome: \'+(currentUser?.name||\'Utilizador\')+\'\\\\nE-mail: \'+email+\'\\\\nID da conta: \'+id+\'\\\\n\\\\nCada conta tem o seu próprio espaço de dados no SQLite. As publicações e definições são carregadas a partir da conta autenticada.\');\n}\n\nlet zyraConfirmResolver=null;\nfunction zyraConfirm(title,message,acceptText=\'Confirmar\',danger=false){\n  $(\'confirmTitle\').textContent=title;$(\'confirmMessage\').textContent=message;\n  $(\'confirmAccept\').textContent=acceptText;$(\'confirmAccept\').classList.toggle(\'danger-confirm\',danger);\n  $(\'confirmModal\').classList.add(\'show\');\n  return new Promise(resolve=>{zyraConfirmResolver=resolve;});\n}\nfunction resolveZYRAConfirm(answer){$(\'confirmModal\').classList.remove(\'show\');if(zyraConfirmResolver){const done=zyraConfirmResolver;zyraConfirmResolver=null;done(!!answer)}}\nasync function logoutZYRA(){\n  if(!await zyraConfirm(\'Terminar sessão\',\'Queres mesmo sair da tua conta ZYRA neste dispositivo?\',\'Terminar sessão\',true))return;\n  try{\n    const response=await fetch(\'/api/logout\',{method:\'POST\',credentials:\'same-origin\'});\n    if(!response.ok)throw new Error(\'Não foi possível terminar a sessão. Tenta novamente.\');\n  }catch(e){toast(e.message||\'Erro ao contactar o servidor.\');return}\n  currentUser=null;\n  if(chatRefreshTimer){clearInterval(chatRefreshTimer);chatRefreshTimer=null}\n  activeChatId=null;\n  $(\'zyraApp\').classList.remove(\'authenticated\');\n  $(\'authScreen\').style.display=\'flex\';\n  $(\'authEmail\').value=\'\';$(\'authPassword\').value=\'\';\n  setAuthMode(\'login\');\n  toast(\'Sessão terminada.\');\n}\nasync function initAuth(){\n  try{\n    const response=await fetch(\'/api/me\',{credentials:\'same-origin\'});\n    const result=await response.json();\n    if(response.ok&&result.user){await enterZYRA(result.user)}\n    else{$(\'authScreen\').style.display=\'flex\';$(\'zyraApp\').classList.remove(\'authenticated\')}\n  }catch(error){\n    console.error(\'ZYRA servidor:\',error);\n    $(\'authError\').textContent=\'Servidor Python desligado. Abre o Pydroid 3, executa ZYRA_CORRIGIDA_LOGIN.py e mantém-no em execução.\';\n  }\n}\nlet zyraHeartbeatTimer=null,zyraNotificationTimer=null;\nasync function zyraHeartbeat(){if(!currentUser||document.visibilityState===\'hidden\')return;try{await socialRequest(\'/api/social/presence\',\'POST\',{})}catch(e){console.warn(\'Presença:\',e.message)}}\nfunction startZYRABackgroundUpdates(){if(zyraHeartbeatTimer)clearInterval(zyraHeartbeatTimer);if(zyraNotificationTimer)clearInterval(zyraNotificationTimer);zyraHeartbeat();zyraHeartbeatTimer=setInterval(zyraHeartbeat,25000);zyraNotificationTimer=setInterval(()=>{if(currentUser&&document.visibilityState===\'visible\'){refreshNotificationBadges();if($(\'alerts\')?.classList.contains(\'active\'))loadNotifications();if($(\'messages\')?.classList.contains(\'active\'))loadChats()}},12000)}\ndocument.addEventListener(\'visibilitychange\',()=>{if(document.visibilityState===\'visible\'&&currentUser){zyraHeartbeat();refreshNotificationBadges();loadNotifications()}});\ninitAuth();\n\n\nlet zyraFeedOffset=0,zyraFeedHasMore=true,zyraFeedBusy=false;\nasync function loadSocialFeed(reset=true){\n if(zyraFeedBusy)return;zyraFeedBusy=true;\n try{\n  if(reset){zyraFeedOffset=0;zyraFeedHasMore=true;}\n  const r=await socialRequest(\'/api/social/feed?limit=30&offset=\'+zyraFeedOffset);\n  const html=r.posts.map(socialPostCard).join(\'\');\n  if(reset)$(\'feed\').innerHTML=html||\'<div class="empty">Ainda não há publicações da comunidade. Sê a primeira pessoa a partilhar!</div>\';\n  else if(html)$(\'feed\').insertAdjacentHTML(\'beforeend\',html);\n  zyraFeedOffset+=r.posts.length;zyraFeedHasMore=r.posts.length===30;\n  let more=$(\'zyraLoadMore\');if(more)more.remove();\n  if(zyraFeedHasMore)$(\'feed\').insertAdjacentHTML(\'beforeend\',\'<button id="zyraLoadMore" class="load-more" onclick="loadSocialFeed(false)">Carregar mais publicações</button>\');\n }catch(e){toast(e.message)}finally{zyraFeedBusy=false;}\n}\nasync function editSocialPost(id){\n const card=document.querySelector(\'#comments-social-\'+id)?.closest(\'.post\');\n const p=(window.zyraLastPosts||[]).find(x=>Number(x.id)===Number(id));\n const current=p?.text||card?.querySelector(\'.posttext\')?.textContent||\'\';\n const text=prompt(\'Editar publicação\',current);if(text===null)return;\n const audience=prompt(\'Privacidade: public, friends ou private\',p?.audience||\'public\');if(audience===null)return;\n try{await socialRequest(\'/api/social/posts/edit\',\'POST\',{post_id:id,text,image:p?.image||String(),audience});await loadSocialFeed(true);if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();toast(\'Publicação atualizada.\')}catch(e){toast(e.message)}\n}\nasync function deleteSocialPost(id){if(!await zyraConfirm(\'Apagar publicação\',\'Esta publicação e as suas interações serão apagadas. Queres continuar?\',\'Apagar\',true))return;try{await socialRequest(\'/api/social/posts/delete\',\'POST\',{post_id:id});await loadSocialFeed(true);if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();toast(\'Publicação apagada.\')}catch(e){toast(e.message)}}\nasync function saveSocialPost(id,button){try{const r=await socialRequest(\'/api/social/posts/save\',\'POST\',{post_id:id});button.textContent=r.saved?\'✓ Guardado\':\'☆ Guardar\';button.classList.toggle(\'on\',r.saved);toast(r.saved?\'Publicação guardada.\':\'Removida dos guardados.\')}catch(e){toast(e.message)}}\nasync function reportSocialPost(id){const reason=prompt(\'Por que motivo queres denunciar? (spam, abuso, conteúdo impróprio, outro)\',\'Outro\');if(reason===null)return;try{await socialRequest(\'/api/social/posts/report\',\'POST\',{post_id:id,reason});toast(\'Denúncia enviada para revisão.\')}catch(e){toast(e.message)}}\n\n\nasync function loadFriends(){try{const r=await socialRequest("/api/social/friends");$("friendRequests").className=r.requests.length?"":"empty";$("friendRequests").innerHTML=r.requests.length?r.requests.map(u=>`<div class="rowline"><span style="flex:1"><b>${esc(u.name)}</b><small class="small" style="display:block">Pedido de amizade</small></span><button class="primary" onclick="respondFriend(${u.id},true)">Aceitar</button><button onclick="respondFriend(${u.id},false)">Recusar</button></div>`).join(""):"Não tens pedidos pendentes.";$("friendList").className=r.friends.length?"":"empty";$("friendList").innerHTML=r.friends.length?r.friends.map(u=>`<div class="rowline"><button class="avatar" onclick="viewUserProfile(${u.id})">${u.avatar?`<img src="${u.avatar}" alt="">`:esc((u.name||"Z").slice(0,1))}</button><span style="flex:1;min-width:0"><b>${esc(u.name)}</b><small class="small" style="display:block">${Number(u.mutual_count)||0} amigos em comum</small></span><button onclick="viewUserProfile(${u.id})">Ver perfil</button></div>`).join(""):"Ainda não tens amigos. Descobre pessoas na ZYRA!"}catch(e){toast(e.message)}}\nasync function addStory(){const text=$("storyText").value.trim(),file=$("storyFile").files[0];if(!text&&!file){toast("Escreve algo ou escolhe uma imagem.");return}try{const img=await fileData(file);await publishZYRAStory(text,img,prefs.audience||"friends");data.stories.unshift({text,image:img});persist();renderStories();closeModal("storyModal");$("storyText").value="";$("storyFile").value="";}catch(e){toast(e.message||"Não foi possível publicar a história.")}}\nlet zyraProfileFriends=[];\nasync function openProfileFriends(targetId){\n const id=Number(targetId||currentUser?.id||0);if(!id)return;\n const box=$("profileFriendsList");box.className="empty";box.textContent="A carregar amigos...";$("profileFriendsModal").classList.add("show");$("closeProfileFriends").onclick=()=>closeModal("profileFriendsModal");\n try{const r=await socialRequest("/api/social/friends?user_id="+id);zyraProfileFriends=r.friends||[];$("profileFriendsSubtitle").textContent=zyraProfileFriends.length+" amigos · números de amigos em comum";\n box.className=zyraProfileFriends.length?"":"empty";\n box.innerHTML=zyraProfileFriends.length?zyraProfileFriends.map(f=>`<div class="rowline"><button class="avatar" onclick="viewUserProfile(${f.id})">${f.avatar?`<img src="${f.avatar}" alt="">`:esc((f.name||"Z").slice(0,1))}</button><span style="flex:1;min-width:0"><b>${esc(f.name)}</b><small class="small" style="display:block">${Number(f.mutual_count)||0} amigos em comum</small></span><button onclick="viewUserProfile(${f.id})">Ver perfil</button></div>`).join(""):"Ainda não há amigos para mostrar.";\n }catch(e){box.textContent=e.message}\n}\nasync function createZYRAGroup(){const name=prompt("Nome do grupo");if(!name)return;const description=prompt("Descrição do grupo (opcional)","")||"";const privacy=confirm("OK = grupo público · Cancelar = grupo privado")?"public":"private";try{await socialRequest("/api/social/groups/create","POST",{name,description,privacy});await loadZYRAGroups();toast("Grupo criado.")}catch(e){toast(e.message)}}\nasync function loadZYRAGroups(){const box=$("zyraGroupsList");if(!box)return;try{const r=await socialRequest("/api/social/groups");box.className=r.groups.length?"":"empty";box.innerHTML=r.groups.length?r.groups.map(g=>`<div class="rowline"><span style="flex:1;min-width:0"><b>${esc(g.name)}</b><small class="small" style="display:block">${esc(g.description||"Comunidade ZYRA")} · ${g.members} membros · ${g.privacy==="private"?"Privado":"Público"}</small></span>${g.joined?"Membro":\'<button class=join-group data-id=\'+g.id+\'>Participar</button>\'}</div>`).join(""):"Ainda não existem grupos. Cria o primeiro!";box.querySelectorAll(".join-group").forEach(b=>b.onclick=()=>joinZYRAGroup(Number(b.dataset.id)))}catch(e){box.textContent=e.message}}\nasync function joinZYRAGroup(id){try{await socialRequest("/api/social/groups/join","POST",{group_id:id});await loadZYRAGroups();toast("Agora fazes parte do grupo.")}catch(e){toast(e.message)}}\nasync function openZYRAAdmin(){const box=$("zyraStatsPanel")||$("zyraAdminPanel");box.innerHTML="A carregar painel...";try{const r=await socialRequest("/api/social/admin/dashboard");if($("zyraAdminEntry"))$("zyraAdminEntry").style.display="block";box.innerHTML=`<div class="grid">${Object.entries(r.stats).map(([k,v])=>`<div class="profile-info-chip"><b>${esc(k.replaceAll("_"," ").toUpperCase())}</b><span>${Number(v)}</span></div>`).join("")}</div><h3>Denúncias pendentes</h3>${r.reports.length?r.reports.map(x=>`<div class="rowline"><span style="flex:1"><b>${esc(x.reporter)}</b><small class="small" style="display:block">${esc(x.reason)} · Publicação: ${esc(x.body||"").slice(0,90)}</small></span><button onclick="reviewZYRAReport(${x.id},\'reviewed\')">Rever</button><button onclick="reviewZYRAReport(${x.id},\'dismissed\')">Arquivar</button></div>`).join(""):"<p class=small>Sem denúncias pendentes.</p>"}`}catch(e){box.innerHTML=`<p class="small">${esc(e.message)}</p>`}}\nasync function reviewZYRAReport(id,action){try{await socialRequest("/api/social/admin/report","POST",{report_id:id,action});await openZYRAAdmin();toast("Denúncia atualizada.")}catch(e){toast(e.message)}}\nasync function publishZYRAStory(text,media="",audience="friends"){try{await socialRequest("/api/social/stories/create","POST",{text,media,media_type:media?"image":"text",audience});toast("História publicada por 24 horas.");}catch(e){toast(e.message)}}\n\n</script>\n</body></html>'
# Extensões de interface V5.9 aplicadas ao HTML base V5.8.
HTML = HTML.replace('<label class="setting-row"><span class="setting-icon">🔔</span><span><b>Notificações</b><small>Ativar avisos nesta demonstração</small></span><input class="toggle" id="prefNotifications" type="checkbox" checked onchange="savePreference(\'notifications\',this.checked)"></label>', '<label class="setting-row"><span class="setting-icon">🔔</span><span><b>Notificações</b><small>Ativar avisos nesta demonstração</small></span><input class="toggle" id="prefNotifications" type="checkbox" checked onchange="savePreference(\'notifications\',this.checked)"></label>'+'\n<div class="settings-group" style="margin:8px 0 12px;padding:10px;border:1px solid #47235e;border-radius:14px"><h3>Notificações dentro da ZYRA</h3>\n<label class="setting-row"><span>❤️ Reações</span><input class="toggle" id="prefNotifyReactions" type="checkbox" checked onchange="savePreference(\'notifyReactions\',this.checked)"></label>\n<label class="setting-row"><span>💬 Comentários</span><input class="toggle" id="prefNotifyComments" type="checkbox" checked onchange="savePreference(\'notifyComments\',this.checked)"></label>\n<label class="setting-row"><span>↩️ Respostas</span><input class="toggle" id="prefNotifyReplies" type="checkbox" checked onchange="savePreference(\'notifyReplies\',this.checked)"></label>\n<label class="setting-row"><span>✉️ Mensagens</span><input class="toggle" id="prefNotifyMessages" type="checkbox" checked onchange="savePreference(\'notifyMessages\',this.checked)"></label>\n<label class="setting-row"><span>👥 Pedidos de amizade</span><input class="toggle" id="prefNotifyFriendRequests" type="checkbox" checked onchange="savePreference(\'notifyFriendRequests\',this.checked)"></label>\n<label class="setting-row"><span>🤝 Amizades aceites</span><input class="toggle" id="prefNotifyFriendAccepted" type="checkbox" checked onchange="savePreference(\'notifyFriendAccepted\',this.checked)"></label></div>')
HTML = HTML.replace('</script>', "\nfunction showReplyBox(postId,commentId){const box=$('reply-box-'+commentId);if(box){box.style.display=box.style.display==='none'?'block':'none';if(box.style.display==='block')$('reply-input-'+commentId)?.focus()}}\nasync function socialReply(postId,commentId){const input=$('reply-input-'+commentId);const text=input?.value.trim();if(!text)return;try{await socialRequest('/api/social/reply','POST',{post_id:postId,comment_id:commentId,text});await loadSocialFeed();const box=$('comments-social-'+postId);if(box)box.style.display='block';toast('Resposta publicada.');refreshNotificationBadges()}catch(e){toast(e.message)}}\n" + '</script>', 1)
HTML = HTML.replace("const comments=(p.comments||[]).map(c=>`<div class=\"commentline\"><b>${esc(c.name)}:</b> ${esc(c.text)}</div>`).join('');", "const comments=(p.comments||[]).map(c=>`<div class=\"commentline\" style=\"${c.parent_comment_id?'margin-left:18px;border-left:2px solid #7436a0;padding-left:9px':''}\"><b>${esc(c.name)}:</b> ${esc(c.text)} <button class=\"miniAction\" onclick=\"showReplyBox(${p.id},${c.id})\">Responder</button><div id=\"reply-box-${c.id}\" style=\"display:none\"><input class=\"field\" id=\"reply-input-${c.id}\" placeholder=\"Escreve a tua resposta\"><button class=\"miniAction\" onclick=\"socialReply(${p.id},${c.id})\">Enviar resposta</button></div></div>`).join('');")
HTML = HTML.replace("friendRequests:'prefFriendRequests'};", "friendRequests:'prefFriendRequests',notifyReactions:'prefNotifyReactions',notifyComments:'prefNotifyComments',notifyReplies:'prefNotifyReplies',notifyMessages:'prefNotifyMessages',notifyFriendRequests:'prefNotifyFriendRequests',notifyFriendAccepted:'prefNotifyFriendAccepted'};")
HTML = HTML.replace("friendRequests:true};", "friendRequests:true,notifyReactions:true,notifyComments:true,notifyReplies:true,notifyMessages:true,notifyFriendRequests:true,notifyFriendAccepted:true};")
HTML = HTML.replace('<title>ZYRA — V5.18</title>', '<title>ZYRA — V5.18</title>')
HTML = HTML.replace('<div class="profiletabs"><button onclick="profileFilter(\'all\')">Tudo</button><button onclick="profileFilter(\'photo\')">Fotos</button><button onclick="profileFilter(\'loop\')">Loops</button><button onclick="profileFilter(\'mention\')">Menções</button></div>', '<div class="profiletabs"><button class="active" data-profile-filter="all" onclick="profileFilter(\'all\',this)">Tudo</button><button data-profile-filter="photo" onclick="profileFilter(\'photo\',this)">Fotos</button><button data-profile-filter="loop" onclick="profileFilter(\'loop\',this)">▶ Loops</button></div>')
HTML = HTML.replace("$('publicPosts').innerHTML=p.posts.length?p.posts.map(post=>`<article class=\"post profilePost\"><p class=\"posttext\">${esc(post.text||'')}</p>${post.image?`<img class=\"postimg\" src=\"${post.image}\" alt=\"Publicação\">`:''}<div class=\"postactions\"><span>♡ ${post.likes} Curtidas</span><span>▢ ${post.comments} Comentários</span><span>${esc(post.time)}</span></div></article>`).join(''):'<div class=\"empty\">Este utilizador ainda não tem publicações.</div>';", "$('publicPosts').innerHTML=p.posts.length?p.posts.map(post=>socialPostCard({...post,owner_id:p.id,name:p.name,avatar:p.avatar})).join(''):'<div class=\"empty\">Este utilizador ainda não tem publicações.</div>'; ")
HTML = HTML.replace("await loadSocialFeed();refreshNotificationBadges()}catch(e){toast(e.message)}}\nfunction toggleSocialReactionPicker", "await loadSocialFeed();if($('profile')?.classList.contains('active'))await renderProfile();refreshNotificationBadges()}catch(e){toast(e.message)}}\nfunction toggleSocialReactionPicker")
HTML = HTML.replace("await loadSocialFeed();const box=$('comments-social-'+id);", "await loadSocialFeed();if($('profile')?.classList.contains('active'))await renderProfile();const box=$('comments-social-'+id);")
HTML = HTML.replace("await loadSocialFeed();const box=$('comments-social-'+postId);", "await loadSocialFeed();if($('profile')?.classList.contains('active'))await renderProfile();const box=$('comments-social-'+postId);")
HTML = HTML.replace('<span class="small"><button type="button" class="friend-count-link" onclick="openProfileFriends()"><b id="profileFriendCount">0</b> amigos</button> · <b id="profilePostCount">0</b> publicações</span>', '<span class="small"><button type="button" class="friend-count-link" onclick="openProfileFriends()"><b id="profileFriendCount">0</b> amigos</button> · <b id="profilePostCount">0</b> publicações · <b id="profileEngagementCount">0</b> reações · <b id="profileLoopCount">0</b> Loops</span>')
HTML = HTML.replace('    $(\'publicPosts\').innerHTML=p.posts.length?p.posts.map(post=>socialPostCard({...post,owner_id:p.id,name:p.name,avatar:p.avatar})).join(\'\'):\'<div class="empty">Este utilizador ainda não tem publicações.</div>\'; ', '    $(\'publicPosts\').innerHTML=p.posts.length?p.posts.map(post=>socialPostCard({...post,owner_id:p.id,name:p.name,avatar:p.avatar})).join(\'\'):\'<div class="empty">Este utilizador ainda não tem publicações.</div>\';')
HTML = HTML.replace('await loadSocialFeed();refreshNotificationBadges()}catch(e){toast(e.message)}}\nfunction toggleSocialReactionPicker', "await loadSocialFeed();if($('profile')?.classList.contains('active'))await renderProfile();refreshNotificationBadges()}catch(e){toast(e.message)}}\nfunction toggleSocialReactionPicker")
HTML = HTML.replace("await loadSocialFeed();const box=$('comments-social-'+id);", "await loadSocialFeed();if($('profile')?.classList.contains('active'))await renderProfile();const box=$('comments-social-'+id);")
HTML = HTML.replace("await loadSocialFeed();const box=$('comments-social-'+postId);", "await loadSocialFeed();if($('profile')?.classList.contains('active'))await renderProfile();const box=$('comments-social-'+postId);")

HTML = HTML.replace('</style>', '.comment-sheet-back{position:fixed;inset:0;z-index:60;background:#000b;display:none;align-items:flex-end;justify-content:center}.comment-sheet-back.show{display:flex}.comment-sheet{width:min(100%,760px);height:min(82vh,760px);background:linear-gradient(155deg,#21102f,#100916 72%);border:1px solid #71318e;border-bottom:0;border-radius:25px 25px 0 0;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 -12px 40px #0009}.comment-sheet-handle{width:44px;height:4px;border-radius:8px;background:#9a83a8;margin:10px auto 8px}.comment-sheet-summary{display:flex;align-items:center;gap:9px;padding:12px 16px;border-bottom:1px solid #4a285b;font-size:14px}.comment-sheet-summary .reaction-bubbles{flex:1;display:flex;gap:3px}.comment-sheet-list{flex:1;overflow:auto;padding:9px 13px 18px;overscroll-behavior:contain}.zyra-comment{display:flex;gap:9px;padding:10px 2px;align-items:flex-start}.zyra-comment.reply{margin-left:35px;border-left:2px solid #71369a;padding-left:10px}.zyra-comment-avatar{width:38px;height:38px;flex:0 0 38px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#8122ff,#e638c6);font-weight:800;border:1px solid #bd6be8}.zyra-comment-bubble{background:#30213b;border-radius:5px 18px 18px 18px;padding:9px 12px;max-width:100%;overflow-wrap:anywhere}.zyra-comment-bubble b{display:block;font-size:13px;margin-bottom:3px;color:#f1dfff}.zyra-comment-bubble p{margin:0;font-size:14px;line-height:1.4}.zyra-comment-actions{display:flex;gap:16px;padding:5px 4px 0;color:#cdb8db;font-size:12px}.zyra-comment-actions button{background:none;border:0;padding:2px 0;color:inherit;font-weight:700}.zyra-comment-actions button.liked{color:#f05bd8}.comment-sheet-compose{padding:10px 12px calc(12px + env(safe-area-inset-bottom));border-top:1px solid #4a285b;background:#160d20}.comment-compose-tools{display:flex;align-items:center;gap:10px;margin-bottom:8px;color:#d8b9ed}.comment-compose-tools button{background:none;border:0;color:inherit;font-size:13px}.comment-compose-row{display:flex;align-items:center;gap:8px}.comment-compose-row input{min-width:0;flex:1;background:#2c2035;border:1px solid #624274;border-radius:24px;padding:12px 14px;color:#fff;outline:none}.comment-send{border:0;border-radius:50%;width:42px;height:42px;background:linear-gradient(135deg,#8520ff,#e735c8);font-size:19px}.create-choice-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0}.create-choice{background:linear-gradient(145deg,#2b1740,#1b1027);border:1px solid #754098;border-radius:18px;padding:20px 10px;text-align:center}.create-choice span{display:block;font-size:34px;margin-bottom:8px}.create-choice b{display:block}.create-choice small{color:#c6add7}.comment-sheet-title{font-weight:800;font-size:16px}.feed-tools{display:flex;gap:8px;margin:8px 0 14px}.feed-tools button,.post-owner-tools button{background:#291638;border:1px solid #62327d;color:#eadcf5;border-radius:12px;padding:9px 12px}.post-owner-tools{display:flex;gap:8px;flex-wrap:wrap;padding:0 12px 12px}.load-more{width:100%;padding:13px;border:1px solid #74379a;border-radius:14px;background:#28143a;color:#fff;margin:5px 0 18px}' + '</style>')
HTML = HTML.replace("activeProfileFilter='loop';document.querySelectorAll('[data-profile-filter]')", "activeProfileFilter='loop';go('profile');document.querySelectorAll('[data-profile-filter]')")
HTML = HTML.replace('</body></html>', '<div class="modalback" id="createChoiceModal" onclick="if(event.target===this)closeModal(\'createChoiceModal\')"><div class="modal"><h2>Criar na ZYRA</h2><p class="small">O que queres partilhar hoje?</p><div class="create-choice-grid"><button class="create-choice" onclick="openPhotoComposer()"><span>📷</span><b>Foto / publicação</b><small>Partilha uma imagem e uma mensagem</small></button><button class="create-choice" onclick="openLoopFromCreate()"><span>▶️</span><b>Loop / vídeo</b><small>Publica um vídeo curto</small></button></div><div class="modalactions"><button onclick="closeModal(\'createChoiceModal\')">Cancelar</button></div></div></div>\n<div class="modalback" id="profileFriendsModal"><div class="modal"><h2>Amigos</h2><p class="small" id="profileFriendsSubtitle">Amigos e amigos em comum</p><div id="profileFriendsList" class="empty">A carregar...</div><div class="modalactions"><button id="closeProfileFriends">Fechar</button></div></div></div><div class="comment-sheet-back" id="commentSheetBack" onclick="if(event.target===this)closeCommentSheet()"><section class="comment-sheet" role="dialog" aria-modal="true" aria-label="Comentários"><div class="comment-sheet-handle"></div><div class="comment-sheet-summary"><span class="reaction-bubbles" id="commentSheetReactions">❤️ 😂 😮</span><span id="commentSheetReactionCount">0</span><span class="comment-sheet-title">Comentários</span><button onclick="closeCommentSheet()" style="background:none;border:0;font-size:22px">×</button></div><div class="comment-sheet-list" id="commentSheetList"></div><div class="comment-sheet-compose"><div class="comment-compose-tools"><button onclick="chooseCommentImage()">▧ Foto</button><button onclick="insertCommentToken(\'GIF \')">GIF</button><button onclick="insertCommentToken(\'@\')">@ Menção</button><button onclick="insertCommentToken(\' 😊\')">☺ Emoji</button><input id="commentImageInput" type="file" accept="image/*" hidden></div><div class="comment-compose-row"><input id="commentSheetInput" placeholder="Comente..." maxlength="1000" onkeydown="if(event.key===\'Enter\')sendSheetComment()"><button class="comment-send" onclick="sendSheetComment()">➤</button></div></div></section></div>' + '</body></html>')
HTML = HTML.replace('</script>', 'let activeCommentPostId=null;let activeCommentCache=[];\nfunction openCreate(){closeModal(\'createModal\');$(\'createChoiceModal\').classList.add(\'show\')}\nfunction openPhotoComposer(){closeModal(\'createChoiceModal\');$(\'createModal\').classList.add(\'show\')}\nfunction openLoopFromCreate(){closeModal(\'createChoiceModal\');const input=$(\'loopFileInput\');if(input)input.click();else toast(\'Abre o teu perfil para carregar um Loop.\')}\nfunction socialPostCard(p){\n activeCommentCache=activeCommentCache||[];window.zyraCommentCache=window.zyraCommentCache||{};window.zyraCommentCache[p.id]=p.comments||[];\n const comments=(p.comments||[]).map(c=>`<div class="commentline" data-comment-id="${c.id}" data-likes="${c.likes||0}" data-liked="${c.liked?1:0}" style="${c.parent_comment_id?\'margin-left:18px;border-left:2px solid #7436a0;padding-left:9px\':\'\'}"><b>${esc(c.name)}:</b> ${esc(c.text)}</div>`).join(\'\');\n const image=p.image?`<img class="postimg" src="${p.image}" alt="Imagem da publicação">`:`<div class="postplaceholder">ZYRA · CONNECT TO THE WORLD</div>`;\n const counts=p.reaction_counts||{};const totalReactions=Object.values(counts).reduce((sum,n)=>sum+(Number(n)||0),0);const reactionSummary=SOCIAL_REACTIONS.filter(([emoji])=>(counts[emoji]||0)>0).slice(0,3).map(([emoji])=>`<span>${emoji}</span>`).join(\'\');const selected=SOCIAL_REACTIONS.find(([emoji])=>emoji===p.my_reaction);const likeIcon=selected?selected[0]:\'♡\';const picker=SOCIAL_REACTIONS.map(([emoji,label])=>`<button class="zyra-reaction-choice" title="${label}" aria-label="${label}" onclick="setSocialReaction(${p.id},\'${emoji}\')">${emoji}</button>`).join(\'\');\n return `<article class="post"><div class="posthead"><button class="post-user-link" onclick="viewUserProfile(${p.owner_id})"><div class="avatar">${p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase())}</div><div class="meta"><b>${esc(p.name)}</b><div class="muted">${esc(p.time)} · 🌐 Público</div></div></button></div><p class="posttext">${esc(p.text||\'\')}</p>${image}<div class="zyra-engagement"><div class="zyra-reaction-summary">${reactionSummary}<span class="zyra-engagement-count">${totalReactions||\'\'}</span></div><span>${(p.comments||[]).length?`${p.comments.length} comentários`:\'\'}</span></div><div class="zyra-reaction-picker" id="reaction-picker-${p.id}" style="display:none">${picker}</div><div class="postactions zyra-post-actions"><button class="${selected?\'on\':\'\'}" onclick="setSocialReaction(${p.id},\'❤️\')">${likeIcon}</button><button onclick="openCommentsSheet(${p.id})">▢ Comentar</button><button onclick="sharePost(${p.id})">↗ Partilhar</button><button onclick="toggleSocialReactionPicker(${p.id})">＋ Reações</button></div><div class="post-owner-tools"><button onclick="saveSocialPost(${p.id},this)">${p.is_saved?"✓ Guardado":"☆ Guardar"}</button>${currentUser&&Number(currentUser.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${p.id})">Editar</button><button onclick="deleteSocialPost(${p.id})">Apagar</button>`:`<button onclick="reportSocialPost(${p.id})">Denunciar</button>`}</div><div class="comments" id="comments-social-${p.id}" style="display:none">${comments}</div></article>`;\n}\nfunction openCommentsSheet(postId){activeCommentPostId=Number(postId);activeCommentCache=(window.zyraCommentCache||{})[postId]||[];const post=document.querySelector(\'#comments-social-\'+postId)?.closest(\'.post\');const summary=post?.querySelector(\'.zyra-reaction-summary\');$(\'commentSheetReactions\').innerHTML=summary?summary.innerHTML:\'❤️ 😂 😮\';$(\'commentSheetReactionCount\').textContent=post?.querySelector(\'.zyra-engagement-count\')?.textContent||\'0\';renderCommentSheet();$(\'commentSheetBack\').classList.add(\'show\');document.body.style.overflow=\'hidden\'}\nfunction closeCommentSheet(){$(\'commentSheetBack\').classList.remove(\'show\');document.body.style.overflow=\'\';activeCommentPostId=null}\nfunction renderCommentSheet(){const list=$(\'commentSheetList\');list.innerHTML=activeCommentCache.length?activeCommentCache.map(c=>`<div class="zyra-comment ${c.parent_comment_id?\'reply\':\'\'}"><div class="zyra-comment-avatar">${esc((c.name||\'Z\').slice(0,1).toUpperCase())}</div><div style="min-width:0;flex:1"><div class="zyra-comment-bubble"><b>${esc(c.name)}</b><p>${esc(c.text)}</p></div><div class="zyra-comment-actions"><button class="${c.liked?\'liked\':\'\'}" onclick="likeSheetComment(${c.id},this)">Curtir · ${c.likes||0}</button><button onclick="replyInSheet(${c.id},${JSON.stringify(c.name||\'membro\')})">Responder</button></div></div></div>`).join(\'\'):\'<div class="empty">Ainda não há comentários. Sê a primeira pessoa a comentar!</div>\';list.scrollTop=list.scrollHeight}\nasync function refreshSheetComments(){const id=activeCommentPostId;await loadSocialFeed();if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();activeCommentCache=(window.zyraCommentCache||{})[id]||[];activeCommentPostId=id;renderCommentSheet()}\nasync function sendSheetComment(){const input=$(\'commentSheetInput\'),text=input.value.trim();if(!activeCommentPostId||!text)return;const id=activeCommentPostId;input.disabled=true;try{const replyTo=Number(input.dataset.replyTo||0);if(replyTo)await socialRequest(\'/api/social/reply\',\'POST\',{post_id:id,comment_id:replyTo,text});else await socialRequest(\'/api/social/comment\',\'POST\',{post_id:id,text});input.value=\'\';input.dataset.replyTo=\'\';input.placeholder=\'Comente...\';await refreshSheetComments();toast(replyTo?\'Resposta publicada.\':\'Comentário publicado.\');refreshNotificationBadges()}catch(e){toast(e.message)}finally{input.disabled=false;input.focus()}}\nfunction replyInSheet(commentId,name){const input=$(\'commentSheetInput\');input.dataset.replyTo=String(commentId);input.placeholder=\'Responder a \'+name+\'...\';input.focus()}\nasync function likeSheetComment(commentId,button){try{const r=await socialRequest(\'/api/social/comment-like\',\'POST\',{comment_id:commentId});button.classList.toggle(\'liked\',r.liked);button.textContent=\'Curtir · \'+r.likes;const c=activeCommentCache.find(x=>x.id===commentId);if(c){c.liked=r.liked;c.likes=r.likes}}catch(e){toast(e.message)}}\nfunction chooseCommentImage(){toast(\'O envio de fotografias nos comentários será adicionado numa próxima etapa.\');}\nfunction insertCommentToken(token){const input=$(\'commentSheetInput\'),start=input.selectionStart||input.value.length;input.value=input.value.slice(0,start)+token+input.value.slice(start);input.focus();input.setSelectionRange(start+token.length,start+token.length)}\n' + '</script>')

HTML = HTML.replace("function socialPostCard(p){", "function socialPostCard(p){window.zyraLastPosts=window.zyraLastPosts||[];window.zyraLastPosts=window.zyraLastPosts.filter(x=>Number(x.id)!==Number(p.id));window.zyraLastPosts.push(p);")

# V5.15: módulos visuais integrados à navegação existente.
HTML = HTML.replace('<section id="groups" class="screen"><h2 class="title">Grupos</h2><div class="empty">Cria comunidades em torno dos teus interesses.</div><button class="primary" onclick="toast(\'A criação de grupos será ativada com a base de dados.\')">＋ Criar grupo</button></section>', r'''<section id="groups" class="screen"><div class="module-head"><div><h2 class="title">👥 Grupos</h2><p class="small">Comunidades para conversar e partilhar.</p></div><button class="primary" onclick="createZYRAGroup()">＋ Criar</button></div><div class="module-card"><input class="field" id="groupFilter" placeholder="Pesquisar comunidades" oninput="filterModuleCards('zyraGroupsList',this.value)"><div id="zyraGroupsList" class="empty">A carregar comunidades...</div></div><div id="zyraGroupDetail" class="module-card" style="display:none"></div></section>''')
HTML = HTML.replace('<section id="market" class="screen"><h2 class="title">ZYRA Market</h2><div class="empty">Espaço para descobrir produtos e serviços da comunidade.</div><button class="primary" onclick="toast(\'Os anúncios do Market precisam de backend.\')">＋ Criar anúncio</button></section>', r'''<section id="market" class="screen"><div class="module-head"><div><h2 class="title">🛍️ ZYRA Market</h2><p class="small">Compra e vende dentro da comunidade.</p></div><button class="primary" onclick="openMarketCreate()">＋ Anunciar</button></div><input class="field" id="marketFilter" placeholder="Pesquisar produtos" oninput="filterModuleCards('marketListings',this.value)"><div id="marketListings" class="empty">A carregar anúncios...</div></section>''')
HTML = HTML.replace('<section id="events" class="screen"><h2 class="title">Eventos</h2><div class="empty">Descobre eventos e encontros da comunidade.</div><button class="primary" onclick="toast(\'A criação de eventos será ativada futuramente.\')">＋ Criar evento</button></section>', r'''<section id="events" class="screen"><div class="module-head"><div><h2 class="title">📅 Eventos</h2><p class="small">Encontros e atividades da comunidade.</p></div><button class="primary" onclick="openEventCreate()">＋ Criar</button></div><div id="zyraEventsList" class="empty">A carregar eventos...</div></section>''')
HTML = HTML.replace('</style>', r'''<style>.module-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}.module-head .title{margin-bottom:2px}.module-card{background:linear-gradient(145deg,#21122f,#120a1b);border:1px solid #51266a;border-radius:20px;padding:13px;margin:12px 0}.module-item{display:flex;gap:11px;align-items:center;padding:13px 4px;border-bottom:1px solid #382044}.module-thumb{width:66px;height:66px;flex:0 0 66px;object-fit:cover;border-radius:14px;background:linear-gradient(135deg,#7120b9,#e832bd)}.module-meta{flex:1;min-width:0}.module-meta b{display:block;overflow-wrap:anywhere}.module-meta small{display:block;color:#c5afd5;margin-top:3px}.module-actions{display:flex;gap:7px;flex-wrap:wrap;margin-top:8px}.module-actions button{background:#392348;border:1px solid #674080;border-radius:11px;padding:8px 11px}.module-actions .primary{background:linear-gradient(100deg,#801bff,#e52ac5);border:0}</style>''')
HTML = HTML.replace('</body></html>', r'''<script>
async function loadZYRAMarket(){const box=$('marketListings');if(!box)return;try{const r=await socialRequest('/api/social/market');box.className=r.listings.length?'module-card':'empty';box.innerHTML=r.listings.length?r.listings.map(x=>`<article class="module-item" data-search="${esc((x.title+' '+x.description+' '+x.category).toLowerCase())}">${x.image_data?`<img class="module-thumb" src="${x.image_data}">`:`<div class="module-thumb"></div>`}<div class="module-meta"><b>${esc(x.title)}</b><small>${esc(x.category)} · ${Number(x.price).toLocaleString('pt-PT')} ${esc(x.currency)} · ${esc(x.seller)}</small><small>${esc(x.description||'Sem descrição')}</small><div class="module-actions">${Number(x.seller_id)===Number(currentUser.id)?`<button onclick="removeMarketListing(${x.id})">Remover anúncio</button>`:`<button class="primary" onclick="contactMarketSeller(${x.id},${jsString(x.title)})">Contactar vendedor</button>`}</div></div></article>`).join(''):'Ainda não existem anúncios. Sê o primeiro a publicar!'}catch(e){box.textContent=e.message}}
function openMarketCreate(){const title=prompt('Nome do produto ou serviço');if(!title)return;const price=prompt('Preço em AOA','0');if(price===null)return;const description=prompt('Descrição','')||'';const category=prompt('Categoria','Outros')||'Outros';createMarketListing(title,price,description,category)}
async function createMarketListing(title,price,description,category){try{await socialRequest('/api/social/market/create','POST',{title,price,description,category,currency:'AOA'});await loadZYRAMarket();toast('Anúncio publicado.')}catch(e){toast(e.message)}}
async function removeMarketListing(id){if(!confirm('Remover este anúncio?'))return;try{await socialRequest('/api/social/market/delete','POST',{listing_id:id});await loadZYRAMarket()}catch(e){toast(e.message)}}
async function contactMarketSeller(id,title){const text=prompt('Mensagem ao vendedor sobre: '+title);if(!text)return;try{await socialRequest('/api/social/market/contact','POST',{listing_id:id,text});toast('Mensagem enviada ao vendedor.')}catch(e){toast(e.message)}}
async function loadZYRAEvents(){const box=$('zyraEventsList');if(!box)return;try{const r=await socialRequest('/api/social/events');box.className=r.events.length?'module-card':'empty';box.innerHTML=r.events.length?r.events.map(e=>`<article class="module-item"><div class="module-thumb" style="display:grid;place-items:center;font-size:28px">📅</div><div class="module-meta"><b>${esc(e.title)}</b><small>🗓 ${esc(e.starts_at.replace('T',' '))} · 📍 ${esc(e.location||'Local a anunciar')}</small><small>${esc(e.owner)} · ${e.attendees} participantes</small><small>${esc(e.description||'')}</small><div class="module-actions">${e.my_status==='going'?`<button onclick="rsvpZYRAEvent(${e.id},'cancelled')">✓ Participação confirmada · Cancelar</button>`:`<button class="primary" onclick="rsvpZYRAEvent(${e.id},'going')">Participar</button>`}<button onclick="rsvpZYRAEvent(${e.id},'interested')">Tenho interesse</button></div></div></article>`).join(''):'Ainda não há eventos. Cria o primeiro!'}catch(e){box.textContent=e.message}}
function openEventCreate(){const title=prompt('Nome do evento');if(!title)return;const starts_at=prompt('Data e hora (AAAA-MM-DDTHH:MM)','2026-12-20T18:00');if(!starts_at)return;const location=prompt('Local','Luanda')||'';const description=prompt('Descrição','')||'';createZYRAEvent(title,starts_at,location,description)}
async function createZYRAEvent(title,starts_at,location,description){try{await socialRequest('/api/social/events/create','POST',{title,starts_at,location,description});await loadZYRAEvents();toast('Evento criado.')}catch(e){toast(e.message)}}
async function rsvpZYRAEvent(id,status){try{await socialRequest('/api/social/events/rsvp','POST',{event_id:id,status});await loadZYRAEvents();toast('Resposta registada.')}catch(e){toast(e.message)}}
function filterModuleCards(id,q){const root=$(id);if(root)root.querySelectorAll('[data-search]').forEach(el=>el.style.display=el.dataset.search.includes(q.toLowerCase())?'':'none')}
async function openZYRAGroup(id){const box=$('zyraGroupDetail');box.style.display='block';box.innerHTML='A carregar comunidade...';try{const r=await socialRequest('/api/social/groups/detail?id='+id);const g=r.group;box.innerHTML=`<h3>${esc(g.name)}</h3><p class="small">${esc(g.description)} · ${g.members} membros</p>${g.joined?`<textarea id="groupPostText" class="field" placeholder="Partilha com o grupo"></textarea><button class="primary" onclick="publishGroupPost(${g.id})">Publicar no grupo</button>`:'<p class="small">Participa para publicar.</p>'}<h3>Publicações</h3>${r.posts.map(p=>`<div class="rowline"><div><b>${esc(p.name)}</b><p>${esc(p.body)}</p></div></div>`).join('')||'<div class="empty">Ainda não há publicações.</div>'}<h3>💬 Conversa do grupo</h3><div class="module-card">${r.messages.slice().reverse().map(m=>`<div class="rowline"><div><b>${esc(m.name)}</b><p>${esc(m.body)}</p></div></div>`).join('')||'<p class="small">Ainda não há mensagens. Começa a conversa!</p>'}${g.joined?`<textarea id="groupMessageText" class="field" placeholder="Escreve para todos os membros..."></textarea><button class="primary" onclick="sendGroupMessage(${g.id})">Enviar mensagem</button>`:''}</div>`;box.scrollIntoView({behavior:'smooth'})}catch(e){box.textContent=e.message}}
async function publishGroupPost(id){const text=$('groupPostText').value.trim();if(!text)return;try{await socialRequest('/api/social/groups/post','POST',{group_id:id,text});await openZYRAGroup(id);toast('Publicação adicionada.')}catch(e){toast(e.message)}}
async function sendGroupMessage(id){const el=$('groupMessageText');const text=el?.value.trim();if(!text)return;try{await socialRequest('/api/social/groups/message','POST',{group_id:id,text});await openZYRAGroup(id);toast('Mensagem enviada ao grupo.')}catch(e){toast(e.message)}}
loadZYRAGroups=async function(){const box=$('zyraGroupsList');if(!box)return;try{const r=await socialRequest('/api/social/groups');window.zyraGroupCache=r.groups||[];box.className=r.groups.length?'':'empty';box.innerHTML=r.groups.length?r.groups.map(g=>`<div class="rowline"><span style="flex:1;min-width:0"><b>${esc(g.name)}</b><small class="small" style="display:block">${esc(g.description||'Comunidade ZYRA')} · ${g.members} membros · ${g.privacy==='private'?'Privado':'Público'}</small></span><button onclick="openZYRAGroup(${g.id})">Abrir</button>${g.joined?'Membro':`<button onclick="joinZYRAGroup(${g.id})">Participar</button>`}</div>`).join(''):'Ainda não existem grupos. Cria o primeiro!'}catch(e){box.textContent=e.message}};
const _searchAll515=searchAll;searchAll=async function(){const q=$('searchInput').value.trim();if(!q){$('searchResults').textContent='Pesquisa pessoas, grupos, produtos e eventos.';return}try{const r=await socialRequest('/api/social/discover?q='+encodeURIComponent(q));const sec=(t,a,fn)=>a.length?`<h3>${t}</h3>${a.map(fn).join('')}`:'';const html=sec('👥 Pessoas',r.users,u=>`<div class="rowline"><b style="flex:1">${esc(u.name)}</b><button onclick="viewUserProfile(${u.id})">Ver perfil</button></div>`)+sec('👥 Grupos',r.groups,g=>`<div class="rowline"><b style="flex:1">${esc(g.name)}</b><button onclick="openZYRAGroup(${g.id})">Abrir</button></div>`)+sec('🛍️ Produtos',r.products,x=>`<div class="rowline"><b style="flex:1">${esc(x.title)}</b><small>${Number(x.price).toLocaleString('pt-PT')} ${esc(x.currency)}</small></div>`)+sec('📅 Eventos',r.events,e=>`<div class="rowline"><b style="flex:1">${esc(e.title)}</b><small>${esc(e.location)}</small></div>`)+sec('📰 Publicações',r.posts,p=>`<div class="rowline"><span style="flex:1"><b>${esc(p.name)}</b><small class="small">${esc(p.body)}</small></span></div>`);$('searchResults').innerHTML=html||'Nenhum resultado encontrado.'}catch(e){$('searchResults').textContent=e.message}};
const zyraGoOriginal=window.go;if(typeof zyraGoOriginal==='function'){window.go=function(screen){zyraGoOriginal(screen);if(screen==='market')loadZYRAMarket();if(screen==='events')loadZYRAEvents();if(screen==='groups')loadZYRAGroups()}};
</script></body></html>''')

HTML = HTML.replace('</body></html>', '<style>\n.composer-expanded{align-items:flex-start;padding:11px;border-radius:22px}.composer-main{flex:1;min-width:0}.composer-expanded #quickPostText{width:100%;min-width:0;border:1px solid #68407d;border-radius:22px;background:#21152d;color:#fff;padding:13px 15px;font-size:14px;outline:none}.composer-expanded #quickPostText:focus{border-color:#d64bff;box-shadow:0 0 0 2px #a52cff33}.composer-tools{display:flex;align-items:center;gap:7px;margin-top:9px;flex-wrap:wrap}.composer-tool{border:1px solid #57316f;border-radius:18px;padding:7px 12px;background:#291936;color:#e7d6f4;font-size:12px}.composer-publish{margin-left:auto;border:0;border-radius:18px;padding:8px 17px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:800;font-size:12px}.chat-notes-heading{display:flex;align-items:baseline;justify-content:space-between;padding:8px 4px 5px}.chat-notes-heading small{color:#bdaaca;font-size:11px}.chat-notes-rail{display:flex;gap:14px;overflow-x:auto;padding:9px 2px 17px;scrollbar-width:none}.chat-notes-rail::-webkit-scrollbar{display:none}.note-person{flex:0 0 68px;width:68px;border:0;background:none;color:#f7efff;display:flex;flex-direction:column;align-items:center;gap:6px;padding:0}.note-person b{font-size:11px;max-width:68px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.note-avatar-wrap{width:62px;height:62px;position:relative;border-radius:50%;padding:3px;background:linear-gradient(135deg,#8b20ff,#ed35c7);box-shadow:0 0 12px #a52cff55}.note-avatar{width:100%;height:100%;border-radius:50%;display:grid;place-items:center;overflow:hidden;background:#2a1937;font-size:22px;font-weight:800;border:2px solid #100817}.note-avatar img{width:100%;height:100%;object-fit:cover}.note-avatar-wrap i{position:absolute;right:-2px;bottom:-1px;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;background:#ed35c7;border:2px solid #08040e;font-style:normal;font-weight:900}.note-bubble{position:absolute;top:-8px;left:50%;transform:translateX(-50%);max-width:100px;padding:4px 7px;border-radius:10px;background:#352044;border:1px solid #9b50bf;font-size:9px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;z-index:2}\n</style><script>\nasync function quickTextPost(){const input=$(\'quickPostText\');const text=(input?.value||\'\').trim();if(!text){toast(\'Escreve o teu texto antes de publicar.\');input?.focus();return}try{await socialRequest(\'/api/social/posts\',\'POST\',{text,image:\'\'});input.value=\'\';await loadSocialFeed(true);toast(\'Publicação de texto partilhada!\')}catch(e){toast(e.message)}}\nfunction chatNoteKey(){return \'zyra_chat_note_\'+String(currentUser?.id||\'guest\')}\nfunction editMyChatNote(){const old=localStorage.getItem(chatNoteKey())||\'\';const note=prompt(\'Escreve uma nota curta para os teus amigos (até 60 caracteres):\',old);if(note===null)return;const clean=note.trim().slice(0,60);if(clean)localStorage.setItem(chatNoteKey(),clean);else localStorage.removeItem(chatNoteKey());renderChatNotes(window.zyraChatsCache||[])}\nfunction renderChatNotes(chats){const rail=$(\'chatNotesRail\');if(!rail)return;const own=localStorage.getItem(chatNoteKey())||\'\';const avatar=currentUser?.avatar||\'\';const ownFace=avatar?`<img src="${avatar}" alt="">`:esc((currentUser?.name||\'Z\').slice(0,1).toUpperCase());rail.innerHTML=`<button class="note-person own-note" onclick="editMyChatNote()"><span class="note-avatar-wrap"><span class="note-avatar">${ownFace}</span><i>＋</i>${own?`<span class="note-bubble">${esc(own)}</span>`:\'\'}</span><b>A tua nota</b></button>`+(chats||[]).filter(c=>c.avatar||c.name).slice(0,20).map(c=>`<button class="note-person friend-note" onclick="openChat(${Number(c.id)},${jsString(c.name||\'Conversa\')})"><span class="note-avatar-wrap"><span class="note-avatar">${c.avatar?`<img src="${c.avatar}" alt="">`:esc((c.name||\'Z\').slice(0,1).toUpperCase())}</span></span><b>${esc(c.name||\'Amigo\')}</b></button>`).join(\'\')}\nloadChats=async function(){try{const r=await socialRequest(\'/api/social/chats\');window.zyraChatsCache=r.chats||[];renderChatNotes(window.zyraChatsCache);$(\'chatList\').innerHTML=window.zyraChatsCache.length?window.zyraChatsCache.map(c=>`<button class="chatRow" onclick="openChat(${Number(c.id)},${jsString(c.name||\'Conversa\')})"><span class="avatar ${c.online?\'is-online\':\'\'}">${c.avatar?`<img class="chatAvatarPhoto" src="${c.avatar}" alt="">`:esc((c.name||\'Z\').slice(0,1).toUpperCase())}</span><span class="chatRow-main"><span class="chatRow-name"><b>${esc(c.name||\'Utilizador\')}</b><small class="chatRow-time">${esc(c.time_label||\'\')}</small></span><span class="chatRow-preview">${esc(c.last_message||\'Nova conversa\')}</span></span><span class="chatRow-end">${c.unread?`<span class="chat-unread">${Number(c.unread)}</span>`:\'\'}</span></button>`).join(\'\'):\'<div class="empty">Ainda não tens conversas. Encontra amigos para começar a conversar.</div>\'}catch(e){$(\'chatList\').innerHTML=`<div class="empty">${esc(e.message)}</div>`;renderChatNotes([])}};\n</script>' + '</body></html>', 1)

def connect_db():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def backup_before_v51_migration():
    """Cria uma cópia integral antes de alterar a tabela de reações existente."""
    if not DB_PATH.exists():
        return None
    try:
        with sqlite3.connect(str(DB_PATH), timeout=15) as check:
            tables = {r[0] for r in check.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            if "social_likes" not in tables:
                return None
            columns = {r[1] for r in check.execute("PRAGMA table_info(social_likes)")}
            if "reaction" in columns:
                return None
        stamp = time.strftime("%Y%m%d_%H%M%S")
        backup_path = DB_PATH.with_name("ZYRA_backup_antes_V5_1_" + stamp + ".db")
        shutil.copy2(DB_PATH, backup_path)
        print("Cópia de segurança criada:", backup_path)
        return backup_path
    except Exception:
        traceback.print_exc()
        raise RuntimeError("Não foi possível criar a cópia de segurança da ZYRA.db. A migração foi interrompida.")



def backup_before_v58_migration():
    """Cópia consistente da base antes da migração V5.8, sem tocar nos dados originais."""
    if not DB_PATH.exists():
        return None
    try:
        with sqlite3.connect(str(DB_PATH), timeout=15) as source:
            tables={r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            version=0
            if "app_meta" in tables:
                row=source.execute("SELECT meta_value FROM app_meta WHERE meta_key='schema_version'").fetchone()
                if row:
                    try: version=int(row[0])
                    except (TypeError,ValueError): version=0
            if version>=58:
                return None
            stamp=time.strftime("%Y%m%d_%H%M%S")
            backup_path=DB_PATH.with_name("ZYRA_backup_antes_V5_8_"+stamp+".db")
            with sqlite3.connect(str(backup_path)) as backup:
                source.backup(backup)
            print("Cópia de segurança V5.8 criada:",backup_path)
            return backup_path
    except Exception:
        traceback.print_exc()
        raise RuntimeError("Não foi possível criar a cópia de segurança antes da atualização V5.8. A migração foi interrompida.")

def backup_before_v59_migration():
    if not DB_PATH.exists(): return None
    with sqlite3.connect(str(DB_PATH), timeout=15) as source:
        tables={r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        version=0
        if "app_meta" in tables:
            row=source.execute("SELECT meta_value FROM app_meta WHERE meta_key='schema_version'").fetchone()
            if row:
                try: version=int(row[0])
                except (TypeError,ValueError): version=0
        if version>=59: return None
        backup_path=DB_PATH.with_name("ZYRA_backup_antes_V5_9_"+time.strftime("%Y%m%d_%H%M%S")+".db")
        with sqlite3.connect(str(backup_path)) as backup: source.backup(backup)
        print("Cópia de segurança V5.9 criada:",backup_path)
        return backup_path



def backup_before_v511_migration():
    if not DB_PATH.exists(): return None
    with sqlite3.connect(str(DB_PATH), timeout=15) as source:
        tables={r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        version=0
        if "app_meta" in tables:
            row=source.execute("SELECT meta_value FROM app_meta WHERE meta_key='schema_version'").fetchone()
            if row:
                try: version=int(row[0])
                except (TypeError,ValueError): version=0
        if version>=60: return None
        backup_path=DB_PATH.with_name("ZYRA_backup_antes_V5_11_"+time.strftime("%Y%m%d_%H%M%S")+".db")
        with sqlite3.connect(str(backup_path)) as backup: source.backup(backup)
        print("Cópia de segurança V5.11 criada:",backup_path)
        return backup_path


def backup_before_v512_migration():
    if not DB_PATH.exists(): return None
    with sqlite3.connect(str(DB_PATH), timeout=15) as source:
        tables={r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        version=0
        if "app_meta" in tables:
            row=source.execute("SELECT meta_value FROM app_meta WHERE meta_key='schema_version'").fetchone()
            if row:
                try: version=int(row[0])
                except (TypeError,ValueError): version=0
        if version>=61: return None
        backup_path=DB_PATH.with_name("ZYRA_backup_antes_V5_12_"+time.strftime("%Y%m%d_%H%M%S")+".db")
        with sqlite3.connect(str(backup_path)) as backup: source.backup(backup)
        print("Cópia de segurança V5.12 criada:",backup_path)
        return backup_path


def backup_before_v513_migration():
    """Backup SQLite consistente antes das tabelas e índices V5.13."""
    if not DB_PATH.exists(): return None
    with sqlite3.connect(str(DB_PATH), timeout=15) as source:
        tables={r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        version=0
        if "app_meta" in tables:
            row=source.execute("SELECT meta_value FROM app_meta WHERE meta_key='schema_version'").fetchone()
            if row:
                try: version=int(row[0])
                except (TypeError,ValueError): version=0
        if version>=62: return None
        backup_path=DB_PATH.with_name("ZYRA_backup_antes_V5_13_"+time.strftime("%Y%m%d_%H%M%S")+".db")
        with sqlite3.connect(str(backup_path)) as backup: source.backup(backup)
        print("Cópia de segurança V5.13 criada:",backup_path)
        return backup_path


def backup_before_v514_migration():
    """Cópia SQLite consistente antes das tabelas da comunidade V5.15."""
    if not DB_PATH.exists(): return None
    with sqlite3.connect(str(DB_PATH), timeout=20) as source:
        tables={r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        version=0
        if "app_meta" in tables:
            row=source.execute("SELECT meta_value FROM app_meta WHERE meta_key='schema_version'").fetchone()
            if row:
                try: version=int(row[0])
                except (TypeError,ValueError): version=0
        if version>=63: return None
        backup_path=DB_PATH.with_name("ZYRA_backup_antes_V5_14_"+time.strftime("%Y%m%d_%H%M%S")+".db")
        with sqlite3.connect(str(backup_path)) as backup: source.backup(backup)
        print("Cópia de segurança V5.15 criada:",backup_path)
        return backup_path



def backup_before_v515_migration():
    if not DB_PATH.exists(): return None
    with sqlite3.connect(str(DB_PATH), timeout=20) as source:
        tables={r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        version=0
        if "app_meta" in tables:
            row=source.execute("SELECT meta_value FROM app_meta WHERE meta_key='schema_version'").fetchone()
            if row:
                try: version=int(row[0])
                except (TypeError,ValueError): version=0
        if version>=65: return None
        backup_path=DB_PATH.with_name("ZYRA_backup_antes_V5_15_"+time.strftime("%Y%m%d_%H%M%S")+".db")
        with sqlite3.connect(str(backup_path)) as backup: source.backup(backup)
        print("Cópia de segurança V5.15 criada:",backup_path)
        return backup_path

def init_db():
    backup_before_v51_migration()
    backup_before_v58_migration()
    backup_before_v59_migration()
    backup_before_v511_migration()
    backup_before_v512_migration()
    backup_before_v513_migration()
    backup_before_v514_migration()
    backup_before_v515_migration()
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS auth_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS auth_sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            expires_at REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS user_states (
            user_id INTEGER PRIMARY KEY,
            state_json TEXT NOT NULL,
            updated_at REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS app_meta (
            meta_key TEXT PRIMARY KEY,
            meta_value TEXT NOT NULL
        );
        INSERT OR IGNORE INTO app_meta(meta_key,meta_value) VALUES('initialized','0');
        INSERT OR IGNORE INTO app_meta(meta_key,meta_value) VALUES('schema_version','57');
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY CHECK(id=1),
            name TEXT NOT NULL DEFAULT 'Cris',
            bio TEXT NOT NULL DEFAULT '',
            city TEXT NOT NULL DEFAULT 'Luanda',
            avatar TEXT NOT NULL DEFAULT '',
            cover TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY,
            owner TEXT NOT NULL DEFAULT 'me',
            name TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT '',
            body TEXT NOT NULL DEFAULT '',
            image TEXT NOT NULL DEFAULT '',
            likes INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id TEXT NOT NULL,
            name TEXT NOT NULL,
            body TEXT NOT NULL,
            FOREIGN KEY(post_id) REFERENCES posts(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS stories (
            id TEXT PRIMARY KEY,
            body TEXT NOT NULL DEFAULT '',
            image TEXT NOT NULL DEFAULT '',
            label TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS saved_posts (
            post_id TEXT PRIMARY KEY
        );
        CREATE TABLE IF NOT EXISTS app_preferences (
            pref_key TEXT PRIMARY KEY,
            pref_value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS social_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            body TEXT NOT NULL DEFAULT '',
            image TEXT NOT NULL DEFAULT '',
            audience TEXT NOT NULL DEFAULT 'public',
            created_at REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_loops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            caption TEXT NOT NULL DEFAULT '',
            video_data TEXT NOT NULL,
            mime_type TEXT NOT NULL DEFAULT 'video/mp4',
            audience TEXT NOT NULL DEFAULT 'public',
            created_at REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_social_loops_user_time ON social_loops(user_id,created_at DESC);
        CREATE TABLE IF NOT EXISTS social_likes (
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            created_at REAL NOT NULL,
            reaction TEXT NOT NULL DEFAULT '❤️',
            PRIMARY KEY(post_id,user_id),
            FOREIGN KEY(post_id) REFERENCES social_posts(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            body TEXT NOT NULL,
            created_at REAL NOT NULL,
            FOREIGN KEY(post_id) REFERENCES social_posts(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_comment_likes (
            comment_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            created_at REAL NOT NULL,
            PRIMARY KEY(comment_id,user_id),
            FOREIGN KEY(comment_id) REFERENCES social_comments(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS friend_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at REAL NOT NULL,
            UNIQUE(sender_id,receiver_id),
            CHECK(sender_id <> receiver_id),
            FOREIGN KEY(sender_id) REFERENCES auth_users(id) ON DELETE CASCADE,
            FOREIGN KEY(receiver_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS friendships (
            user_low INTEGER NOT NULL,
            user_high INTEGER NOT NULL,
            created_at REAL NOT NULL,
            PRIMARY KEY(user_low,user_high),
            CHECK(user_low < user_high),
            FOREIGN KEY(user_low) REFERENCES auth_users(id) ON DELETE CASCADE,
            FOREIGN KEY(user_high) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            actor_id INTEGER,
            kind TEXT NOT NULL,
            entity_id INTEGER,
            body TEXT NOT NULL,
            created_at REAL NOT NULL,
            read_at REAL,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE,
            FOREIGN KEY(actor_id) REFERENCES auth_users(id) ON DELETE SET NULL
        );
        CREATE INDEX IF NOT EXISTS idx_notifications_user_time ON notifications(user_id,created_at DESC);
        CREATE TABLE IF NOT EXISTS user_presence (
            user_id INTEGER PRIMARY KEY,
            last_seen REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_user_presence_seen ON user_presence(last_seen);
        CREATE TABLE IF NOT EXISTS direct_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            body TEXT NOT NULL DEFAULT '',
            image TEXT NOT NULL DEFAULT '',
            created_at REAL NOT NULL,
            read_at REAL,
            FOREIGN KEY(sender_id) REFERENCES auth_users(id) ON DELETE CASCADE,
            FOREIGN KEY(receiver_id) REFERENCES auth_users(id) ON DELETE CASCADE,
            CHECK(sender_id <> receiver_id)
        );
        CREATE INDEX IF NOT EXISTS idx_direct_messages_pair_time
            ON direct_messages(sender_id,receiver_id,created_at);
        CREATE INDEX IF NOT EXISTS idx_direct_messages_receiver_read
            ON direct_messages(receiver_id,read_at);
        """)
        # Migração V5.8: acrescenta público às publicações antigas sem alterar o seu conteúdo.
        post_columns = {row[1] for row in db.execute("PRAGMA table_info(social_posts)")}
        if "audience" not in post_columns:
            db.execute("ALTER TABLE social_posts ADD COLUMN audience TEXT NOT NULL DEFAULT 'public'")
        db.execute("CREATE INDEX IF NOT EXISTS idx_social_posts_owner_time ON social_posts(user_id,created_at DESC)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_social_posts_audience ON social_posts(audience,created_at DESC)")
        db.execute("CREATE TABLE IF NOT EXISTS social_saved_posts (post_id INTEGER NOT NULL,user_id INTEGER NOT NULL,created_at REAL NOT NULL,PRIMARY KEY(post_id,user_id),FOREIGN KEY(post_id) REFERENCES social_posts(id) ON DELETE CASCADE,FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_social_saved_user_time ON social_saved_posts(user_id,created_at DESC)")
        db.execute("CREATE TABLE IF NOT EXISTS social_reports (id INTEGER PRIMARY KEY AUTOINCREMENT,reporter_id INTEGER NOT NULL,post_id INTEGER NOT NULL,reason TEXT NOT NULL,created_at REAL NOT NULL,status TEXT NOT NULL DEFAULT 'pending',UNIQUE(reporter_id,post_id),FOREIGN KEY(reporter_id) REFERENCES auth_users(id) ON DELETE CASCADE,FOREIGN KEY(post_id) REFERENCES social_posts(id) ON DELETE CASCADE)")
        # V5.15: comunidades, histórias, interações em Loops, bloqueios e administração.
        db.executescript("""
        CREATE TABLE IF NOT EXISTS social_groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
            privacy TEXT NOT NULL DEFAULT 'public', owner_id INTEGER NOT NULL, created_at REAL NOT NULL,
            FOREIGN KEY(owner_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_group_members (
            group_id INTEGER NOT NULL, user_id INTEGER NOT NULL, role TEXT NOT NULL DEFAULT 'member', joined_at REAL NOT NULL,
            PRIMARY KEY(group_id,user_id), FOREIGN KEY(group_id) REFERENCES social_groups(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_group_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT, group_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            body TEXT NOT NULL, created_at REAL NOT NULL,
            FOREIGN KEY(group_id) REFERENCES social_groups(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_group_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT, group_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            body TEXT NOT NULL, created_at REAL NOT NULL,
            FOREIGN KEY(group_id) REFERENCES social_groups(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_group_messages_time ON social_group_messages(group_id,created_at DESC);
        CREATE TABLE IF NOT EXISTS market_listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT, seller_id INTEGER NOT NULL, title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '', price REAL NOT NULL CHECK(price>=0), currency TEXT NOT NULL DEFAULT 'AOA',
            category TEXT NOT NULL DEFAULT 'Outros', image_data TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'active', created_at REAL NOT NULL,
            FOREIGN KEY(seller_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS market_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT, listing_id INTEGER NOT NULL, sender_id INTEGER NOT NULL, body TEXT NOT NULL, created_at REAL NOT NULL,
            FOREIGN KEY(listing_id) REFERENCES market_listings(id) ON DELETE CASCADE, FOREIGN KEY(sender_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
            location TEXT NOT NULL DEFAULT '', starts_at TEXT NOT NULL, visibility TEXT NOT NULL DEFAULT 'public', created_at REAL NOT NULL,
            FOREIGN KEY(owner_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_event_attendees (
            event_id INTEGER NOT NULL, user_id INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'going', updated_at REAL NOT NULL,
            PRIMARY KEY(event_id,user_id), FOREIGN KEY(event_id) REFERENCES zyra_events(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_stories (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, body TEXT NOT NULL DEFAULT '',
            media_data TEXT NOT NULL DEFAULT '', media_type TEXT NOT NULL DEFAULT 'text', audience TEXT NOT NULL DEFAULT 'friends',
            created_at REAL NOT NULL, expires_at REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_story_views (
            story_id INTEGER NOT NULL, user_id INTEGER NOT NULL, viewed_at REAL NOT NULL,
            PRIMARY KEY(story_id,user_id), FOREIGN KEY(story_id) REFERENCES social_stories(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_loop_likes (
            loop_id INTEGER NOT NULL, user_id INTEGER NOT NULL, created_at REAL NOT NULL,
            PRIMARY KEY(loop_id,user_id), FOREIGN KEY(loop_id) REFERENCES social_loops(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_loop_comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, loop_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            body TEXT NOT NULL, created_at REAL NOT NULL,
            FOREIGN KEY(loop_id) REFERENCES social_loops(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_loop_views (
            loop_id INTEGER NOT NULL, user_id INTEGER NOT NULL, viewed_at REAL NOT NULL,
            PRIMARY KEY(loop_id,user_id), FOREIGN KEY(loop_id) REFERENCES social_loops(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_blocks (
            blocker_id INTEGER NOT NULL, blocked_id INTEGER NOT NULL, created_at REAL NOT NULL,
            PRIMARY KEY(blocker_id,blocked_id), CHECK(blocker_id<>blocked_id),
            FOREIGN KEY(blocker_id) REFERENCES auth_users(id) ON DELETE CASCADE,
            FOREIGN KEY(blocked_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_admin_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, admin_id INTEGER NOT NULL, action TEXT NOT NULL,
            target_type TEXT NOT NULL, target_id INTEGER, details TEXT NOT NULL DEFAULT '', created_at REAL NOT NULL,
            FOREIGN KEY(admin_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS social_group_post_likes (post_id INTEGER NOT NULL,user_id INTEGER NOT NULL,created_at REAL NOT NULL,PRIMARY KEY(post_id,user_id),FOREIGN KEY(post_id) REFERENCES social_group_posts(id) ON DELETE CASCADE,FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS social_group_post_comments (id INTEGER PRIMARY KEY AUTOINCREMENT,post_id INTEGER NOT NULL,user_id INTEGER NOT NULL,body TEXT NOT NULL,created_at REAL NOT NULL,FOREIGN KEY(post_id) REFERENCES social_group_posts(id) ON DELETE CASCADE,FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE);
        CREATE INDEX IF NOT EXISTS idx_group_comments_post ON social_group_post_comments(post_id,created_at);
        CREATE INDEX IF NOT EXISTS idx_group_posts_time ON social_group_posts(group_id,created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_stories_expiry ON social_stories(expires_at);
        CREATE INDEX IF NOT EXISTS idx_groups_privacy ON social_groups(privacy,created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_market_active ON market_listings(status,created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_events_start ON zyra_events(starts_at);
        """)
        group_columns={row[1] for row in db.execute("PRAGMA table_info(social_groups)")}
        for col,definition in [("category","TEXT NOT NULL DEFAULT 'Geral'"),("rules","TEXT NOT NULL DEFAULT ''"),("cover","TEXT NOT NULL DEFAULT ''"),("join_approval","INTEGER NOT NULL DEFAULT 0")]:
            if col not in group_columns: db.execute(f"ALTER TABLE social_groups ADD COLUMN {col} {definition}")
        group_post_columns={row[1] for row in db.execute("PRAGMA table_info(social_group_posts)")}
        if "image_data" not in group_post_columns: db.execute("ALTER TABLE social_group_posts ADD COLUMN image_data TEXT NOT NULL DEFAULT ''")
        if "media_type" not in group_post_columns: db.execute("ALTER TABLE social_group_posts ADD COLUMN media_type TEXT NOT NULL DEFAULT ''")
        db.execute("INSERT INTO app_meta(meta_key,meta_value) VALUES('schema_version','65') ON CONFLICT(meta_key) DO UPDATE SET meta_value='65'")
        # Migração segura: reações antigas passam a ❤️ Amei sem perder registos.
        reaction_columns = {row[1] for row in db.execute("PRAGMA table_info(social_likes)")}
        if "reaction" not in reaction_columns:
            db.execute("ALTER TABLE social_likes ADD COLUMN reaction TEXT NOT NULL DEFAULT '❤️'")
        db.execute("CREATE INDEX IF NOT EXISTS idx_social_likes_reaction ON social_likes(post_id,reaction)")
        # Migração segura para bases V4 já existentes.
        message_columns = {row[1] for row in db.execute("PRAGMA table_info(direct_messages)")}
        if "image" not in message_columns:
            db.execute("ALTER TABLE direct_messages ADD COLUMN image TEXT NOT NULL DEFAULT ''")
        db.execute(
            "INSERT OR IGNORE INTO profiles(id,name,bio,city) VALUES(1,'Cris','Criar, não só pensar.','Luanda')"
        )
        comment_columns={row[1] for row in db.execute("PRAGMA table_info(social_comments)")}
        if "parent_comment_id" not in comment_columns:
            db.execute("ALTER TABLE social_comments ADD COLUMN parent_comment_id INTEGER REFERENCES social_comments(id) ON DELETE CASCADE")
        db.execute("CREATE INDEX IF NOT EXISTS idx_social_comments_parent ON social_comments(parent_comment_id)")
        db.execute("UPDATE app_meta SET meta_value='63' WHERE meta_key='schema_version'")

def load_state():
    with connect_db() as db:
        profile = db.execute("SELECT * FROM profiles WHERE id=1").fetchone()
        posts = []
        for row in db.execute("SELECT * FROM posts ORDER BY rowid DESC"):
            item = dict(row)
            item["time"] = item.pop("created_at")
            item["text"] = item.pop("body")
            item["comments"] = [
                {"name": c["name"], "text": c["body"]}
                for c in db.execute(
                    "SELECT name,body FROM comments WHERE post_id=? ORDER BY id",
                    (item["id"],)
                )
            ]
            posts.append(item)
        stories = [
            {"id": r["id"], "text": r["body"], "image": r["image"], "label": r["label"]}
            for r in db.execute("SELECT * FROM stories ORDER BY rowid DESC")
        ]
        saved = [r["post_id"] for r in db.execute("SELECT post_id FROM saved_posts")]
        preferences = {
            r["pref_key"]: json.loads(r["pref_value"])
            for r in db.execute("SELECT pref_key,pref_value FROM app_preferences")
        }
        return {
            "name": profile["name"], "bio": profile["bio"], "city": profile["city"],
            "avatar": profile["avatar"], "cover": profile["cover"],
            "posts": posts, "stories": stories, "saved": saved,
            "preferences": preferences
        }

def save_state(state):
    if not isinstance(state, dict):
        raise ValueError("O conteúdo enviado tem de ser um objeto JSON.")
    name = str(state.get("name", "Cris"))[:80]
    bio = str(state.get("bio", ""))[:500]
    city = str(state.get("city", "Luanda"))[:100]
    avatar = str(state.get("avatar", ""))
    cover = str(state.get("cover", ""))
    posts = state.get("posts", [])
    stories = state.get("stories", [])
    saved = state.get("saved", [])
    preferences = state.get("preferences", {})
    if not isinstance(posts, list) or not isinstance(stories, list):
        raise ValueError("Lista de publicações ou histórias inválida.")
    if len(posts) > 5000 or len(stories) > 1000:
        raise ValueError("Limite de itens excedido.")
    with connect_db() as db:
        db.execute("BEGIN")
        db.execute(
            """INSERT INTO profiles(id,name,bio,city,avatar,cover)
               VALUES(1,?,?,?,?,?)
               ON CONFLICT(id) DO UPDATE SET
               name=excluded.name,bio=excluded.bio,city=excluded.city,
               avatar=excluded.avatar,cover=excluded.cover""",
            (name, bio, city, avatar, cover)
        )
        db.execute("DELETE FROM comments")
        db.execute("DELETE FROM posts")
        for post in posts:
            if not isinstance(post, dict) or not post.get("id"):
                continue
            pid = str(post["id"])[:100]
            db.execute(
                """INSERT INTO posts(id,owner,name,created_at,body,image,likes)
                   VALUES(?,?,?,?,?,?,?)""",
                (pid, str(post.get("owner", "me"))[:30],
                 str(post.get("name", name))[:80],
                 str(post.get("time", ""))[:80],
                 str(post.get("text", ""))[:10000],
                 str(post.get("image", "")),
                 max(0, min(int(post.get("likes", 0)), 100000000)))
            )
            for comment in post.get("comments", [])[:1000]:
                if isinstance(comment, dict):
                    db.execute(
                        "INSERT INTO comments(post_id,name,body) VALUES(?,?,?)",
                        (pid, str(comment.get("name", ""))[:80],
                         str(comment.get("text", ""))[:3000])
                    )
        db.execute("DELETE FROM stories")
        for index, story in enumerate(stories):
            if isinstance(story, dict):
                sid = str(story.get("id") or ("story-" + str(index)))[:100]
                db.execute(
                    "INSERT INTO stories(id,body,image,label) VALUES(?,?,?,?)",
                    (sid, str(story.get("text", ""))[:3000],
                     str(story.get("image", "")),
                     str(story.get("label", ""))[:100])
                )
        db.execute("DELETE FROM saved_posts")
        for post_id in saved:
            db.execute("INSERT OR IGNORE INTO saved_posts(post_id) VALUES(?)",
                       (str(post_id)[:100],))
        db.execute("DELETE FROM app_preferences")
        if isinstance(preferences, dict):
            for key, value in preferences.items():
                db.execute(
                    "INSERT OR REPLACE INTO app_preferences(pref_key,pref_value) VALUES(?,?)",
                    (str(key)[:80], json.dumps(value, ensure_ascii=False))
                )
        db.execute("UPDATE app_meta SET meta_value='1' WHERE meta_key='initialized'")

def has_saved_state():
    with connect_db() as db:
        row = db.execute("SELECT meta_value FROM app_meta WHERE meta_key='initialized'").fetchone()
        return bool(row and row["meta_value"] == "1")


def password_record(password, salt_hex=None):
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 180000)
    return salt.hex(), digest.hex()

def verify_password(password, salt_hex, digest_hex):
    salt, digest = password_record(password, salt_hex)
    return hmac.compare_digest(digest, digest_hex)

def default_user_state(name):
    return {
        "name": name, "bio": "Criar, não só pensar.", "city": "Luanda",
        "avatar": "", "cover": "", "posts": [], "stories": [], "saved": [],
        "preferences": {
            "dark": True, "notifications": True, "autoplay": False,
            "dataSaver": False, "language": "pt", "audience": "public",
            "friendRequests": True, "notifyReactions": True, "notifyComments": True, "notifyReplies": True, "notifyMessages": True, "notifyFriendRequests": True, "notifyFriendAccepted": True
        }
    }

def create_notification(db, recipient_id, actor_id, kind, entity_id, body, created_at=None):
    row=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(recipient_id,)).fetchone()
    try: prefs=json.loads(row["state_json"]).get("preferences",{}) if row else {}
    except (TypeError,ValueError): prefs={}
    if prefs.get("notifications",True) is False: return False
    key={"reaction":"notifyReactions","comment":"notifyComments","reply":"notifyReplies","message":"notifyMessages","friend_request":"notifyFriendRequests","friend_accepted":"notifyFriendAccepted"}.get(kind)
    if key and prefs.get(key,True) is False: return False
    db.execute("INSERT INTO notifications(user_id,actor_id,kind,entity_id,body,created_at) VALUES(?,?,?,?,?,?)",(recipient_id,actor_id,kind,entity_id,body,created_at or time.time()))
    return True


def token_digest(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def create_session(user_id):
    token = secrets.token_urlsafe(40)
    with connect_db() as db:
        db.execute("DELETE FROM auth_sessions WHERE expires_at < ?", (time.time(),))
        db.execute(
            "INSERT INTO auth_sessions(token_hash,user_id,expires_at) VALUES(?,?,?)",
            (token_digest(token), user_id, time.time() + 60 * 60 * 24 * 30)
        )
    return token

def get_user_for_token(token):
    if not token:
        return None
    with connect_db() as db:
        row = db.execute(
            """SELECT u.id,u.name,u.email FROM auth_sessions s
               JOIN auth_users u ON u.id=s.user_id
               WHERE s.token_hash=? AND s.expires_at>?""",
            (token_digest(token), time.time())
        ).fetchone()
        return dict(row) if row else None

def load_user_state(user_id):
    with connect_db() as db:
        row = db.execute("SELECT state_json FROM user_states WHERE user_id=?", (user_id,)).fetchone()
        user = db.execute("SELECT name FROM auth_users WHERE id=?", (user_id,)).fetchone()
        if not user:
            raise ValueError("Conta não encontrada.")
        if not row:
            return default_user_state(user["name"]), False
        return json.loads(row["state_json"]), True

def save_user_state(user_id, state):
    if not isinstance(state, dict):
        raise ValueError("Dados da conta inválidos.")
    state = dict(state)
    state["name"] = str(state.get("name", "Utilizador"))[:60]
    state["bio"] = str(state.get("bio", ""))[:500]
    state["city"] = str(state.get("city", "Luanda"))[:100]
    if not isinstance(state.get("posts", []), list) or not isinstance(state.get("stories", []), list):
        raise ValueError("Publicações ou histórias inválidas.")
    if len(state.get("posts", [])) > 5000 or len(state.get("stories", [])) > 1000:
        raise ValueError("Limite de conteúdo excedido.")
    encoded = json.dumps(state, ensure_ascii=False, separators=(",", ":"))
    if len(encoded.encode("utf-8")) > MAX_BODY:
        raise ValueError("Os dados desta conta excedem o limite permitido.")
    with connect_db() as db:
        db.execute(
            """INSERT INTO user_states(user_id,state_json,updated_at) VALUES(?,?,?)
               ON CONFLICT(user_id) DO UPDATE SET
               state_json=excluded.state_json,updated_at=excluded.updated_at""",
            (user_id, encoded, time.time())
        )
        db.execute("UPDATE auth_users SET name=? WHERE id=?", (state["name"], user_id))


# V5.16 — restaura realce da navegação, menu contextual e painel administrativo claro.
HTML = HTML.replace('</style>', r"""
/* V5.16: identidade visual e menus contextuais */
.tabs .tab{color:#f5eaff!important;background:transparent!important;border:0!important;border-bottom:3px solid transparent!important;border-radius:0!important;box-shadow:none!important}
.tabs .tab.active{color:#df72ff!important;border-bottom-color:#ed35c7!important;text-shadow:0 0 12px #d02cff!important}
.tabs .tab.active:after{content:none!important}
.posthead{position:relative}
.post-menu-trigger{margin-left:auto;flex:0 0 38px;width:38px;height:38px;border:1px solid #58316f;border-radius:50%;background:#281638;color:#f2dfff;font-size:22px;line-height:1}
.post-menu{display:none;position:absolute;right:10px;top:54px;z-index:8;width:min(245px,75vw);padding:7px;background:#21132f;border:1px solid #8a3ab1;border-radius:16px;box-shadow:0 12px 32px #000b}
.post-menu.open{display:block}
.post-menu button{display:flex;width:100%;align-items:center;gap:10px;padding:12px 10px;border:0;border-radius:10px;background:transparent;color:#f6eaff;text-align:left;font-size:13px}
.post-menu button:active,.post-menu button:hover{background:#48205f}
.post-menu button.danger{color:#ff91ac}
.admin-help{padding:13px;border:1px solid #70418b;border-radius:14px;background:#21132f;color:#ead9f6;line-height:1.5}
.admin-stat{min-height:90px;display:flex;flex-direction:column;justify-content:space-between}
.admin-stat strong{font-size:26px;color:#e7a0ff}
""" + '</style>')
# Give every top and bottom navigation item a stable screen target.
import re
HTML = re.sub(r'<button class="tab( active)?"([^>]*?)onclick="go\(\'([^\']+)\',this\)"', lambda m: '<button class="tab'+(m.group(1) or '')+'"'+m.group(2)+'data-screen="'+m.group(3)+'" onclick="go(\''+m.group(3)+'\',this)"', HTML)
HTML = re.sub(r'<button class="(navbtn|zyraMini)( active)?"([^>]*?)onclick="go\(\'([^\']+)\',this\)"', lambda m: '<button class="'+m.group(1)+(m.group(2) or '')+'"'+m.group(3)+'data-screen="'+m.group(4)+'" onclick="go(\''+m.group(4)+'\',this)"', HTML)
old_go="function go(id,el){document.querySelectorAll('.screen').forEach(s=>s.classList.toggle('active',s.id===id));document.querySelectorAll('.tab,.navbtn,.zyraMini').forEach(x=>x.classList.remove('active'));if(el)el.classList.add('active');window.scrollTo({top:0,behavior:'smooth'});if(id==='profile'){renderProfile();}if(id==='saved')renderSaved();if(id==='friends')loadFriends();if(id==='messages'&&!activeChatId)loadChats();if(id==='home')loadSocialFeed();if(id==='alerts')loadNotifications()}"
new_go="function go(id,el){document.querySelectorAll('.screen').forEach(s=>s.classList.toggle('active',s.id===id));document.querySelectorAll('.tab,.navbtn,.zyraMini').forEach(x=>x.classList.toggle('active',x.dataset.screen===id));if(el&&!el.dataset.screen)el.classList.add('active');window.scrollTo({top:0,behavior:'smooth'});if(id==='profile'){renderProfile();}if(id==='saved')renderSaved();if(id==='friends')loadFriends();if(id==='messages'&&!activeChatId)loadChats();if(id==='home')loadSocialFeed();if(id==='alerts')loadNotifications();if(id==='stats')openZYRAAdmin()}"
if old_go in HTML: HTML=HTML.replace(old_go,new_go)
# Replace the social post header end with a three-dot contextual menu.
old_header='</button></div><p class="posttext">${esc(p.text||\'\')}</p>'
new_header='</button><button class="post-menu-trigger" aria-label="Mais opções da publicação" title="Mais opções" onclick="togglePostMenu(event,${p.id})">⋮</button><div class="post-menu" id="post-menu-${p.id}"><button onclick="saveSocialPost(${p.id},this)">☆ Guardar publicação</button><button onclick="copySocialPostLink(${p.id})">🔗 Copiar ligação</button>${currentUser&&Number(currentUser.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${p.id})">✎ Editar publicação</button><button class="danger" onclick="deleteSocialPost(${p.id})">⌫ Apagar publicação</button>`:`<button onclick="reportSocialPost(${p.id})">⚑ Denunciar publicação</button><button class="danger" onclick="blockSocialPostAuthor(${p.owner_id})">⊘ Bloquear utilizador</button>`}</div></div><p class="posttext">${esc(p.text||\'\')}</p>'
if old_header in HTML: HTML=HTML.replace(old_header,new_header)
# Remove the old permanently visible secondary action row; actions now live under ⋮.
old_tools='<div class="post-owner-tools"><button onclick="saveSocialPost(${p.id},this)">${p.is_saved?"✓ Guardado":"☆ Guardar"}</button>${currentUser&&Number(currentUser.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${p.id})">Editar</button><button onclick="deleteSocialPost(${p.id})">Apagar</button>`:`<button onclick="reportSocialPost(${p.id})">Denunciar</button>`}</div>'
HTML=HTML.replace(old_tools,'')
# Make navigation state consistent even when a destination is opened from a different navigation bar.
extra_js=r"""
function togglePostMenu(ev,id){ev?.stopPropagation();document.querySelectorAll('.post-menu.open').forEach(m=>{if(m.id!=='post-menu-'+id)m.classList.remove('open')});const menu=$('post-menu-'+id);if(menu)menu.classList.toggle('open')}
document.addEventListener('click',ev=>{if(!ev.target.closest('.post-menu')&&!ev.target.closest('.post-menu-trigger'))document.querySelectorAll('.post-menu.open').forEach(m=>m.classList.remove('open'))});
async function copySocialPostLink(id){const url=location.origin+'/#post-'+id;try{if(navigator.clipboard?.writeText)await navigator.clipboard.writeText(url);else{const t=document.createElement('textarea');t.value=url;document.body.appendChild(t);t.select();document.execCommand('copy');t.remove()}toast('Ligação copiada.')}catch(e){toast('Não foi possível copiar a ligação neste navegador.')}}
async function blockSocialPostAuthor(userId){if(!await zyraConfirm('Bloquear utilizador','Queres bloquear este utilizador? Deixarás de ver as suas publicações.','Bloquear',true))return;try{await socialRequest('/api/social/block','POST',{user_id:userId});document.querySelectorAll('.post-menu.open').forEach(m=>m.classList.remove('open'));await loadSocialFeed();toast('Utilizador bloqueado.')}catch(e){toast(e.message)}}
"""
HTML=HTML.replace('</script>',extra_js+'\n</script>',1)
# Admin panel reports a useful configuration message instead of silently failing when the owner is not configured.
old_catch='}catch(e){box.innerHTML=`<p class="small">${esc(e.message)}</p>`}}'
new_catch='}catch(e){box.innerHTML=`<div class="admin-help"><b>Painel profissional protegido</b><p>${esc(e.message)}</p><p>Para ativar as estatísticas, define ZYRA_ADMIN_EMAILS com o e-mail da conta administradora no ambiente onde o servidor Python é iniciado. O painel não fica aberto a utilizadores comuns.</p></div>`;if($("zyraAdminEntry"))$("zyraAdminEntry").style.display="block"}}'
if old_catch in HTML: HTML=HTML.replace(old_catch,new_catch,1)
# Label the existing chart/profile shortcut accurately while retaining the current profile destination.
HTML=HTML.replace('aria-label="Estatísticas" data-screen="stats" onclick="go(\'stats\',this)"','aria-label="Estatísticas" title="Painel de estatísticas" data-screen="stats" onclick="go(\'stats\',this)"')



# V5.18 — restaura ações de criação, navegação de conversas, perfis e ações do feed.
HTML = HTML.replace(
    '<div class="modalactions"><button onclick="closeModal(\'createChoiceModal\')">Cancelar</button></div>',
    '<button class="create-choice create-text-choice" onclick="openTextOnlyComposer()"><span>✍️</span><b>Publicação de texto</b><small>Partilha apenas uma mensagem</small></button><div class="modalactions"><button onclick="closeModal(\'createChoiceModal\')">Cancelar</button></div>',
    1
)
HTML = HTML.replace('</style>', r"""
/* V5.18 — acabamento do compositor, navegação e ações do feed */
.create-choice-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
.create-text-choice{width:100%;margin:0 0 12px;display:block}
.zyra-post-actions{display:flex!important;visibility:visible!important;opacity:1!important;min-height:48px;gap:4px}
.zyra-post-actions button{display:flex!important;align-items:center;justify-content:center;gap:5px;min-width:0;padding:8px 4px;font-size:12px}
.zyra-post-actions button .zyra-action-icon{font-size:17px}
.post-user-link{display:flex;align-items:center;gap:10px;flex:1;min-width:0;padding:0;border:0;background:transparent;color:inherit;text-align:left}
.post-user-link .avatar{flex:0 0 45px}
.post-menu-trigger{margin-left:auto;flex:0 0 38px;width:38px;height:38px;border:1px solid #58316f;border-radius:50%;background:#281638;color:#f2dfff;font-size:22px}
.post-menu{display:none;position:absolute;right:10px;top:54px;z-index:15;width:min(245px,75vw);padding:7px;background:#21132f;border:1px solid #8a3ab1;border-radius:16px;box-shadow:0 12px 32px #000b}
.post-menu.open{display:block}
.post-menu button{display:flex;width:100%;align-items:center;gap:10px;padding:12px 10px;border:0;border-radius:10px;background:transparent;color:#f6eaff;text-align:left;font-size:13px}
.post-menu button.danger{color:#ff91ac}
.posthead{position:relative}
.chat-notes-rail{min-height:115px}
.note-person{cursor:pointer}
.tab,.navbtn{touch-action:manipulation}
""" + '</style>')
HTML = HTML.replace('</body></html>', r"""
<script>
/* Criar: mantém o painel de opções da referência V5.14 e inclui publicação só de texto. */
function openCreate(){
  const old=$('createModal');if(old)old.classList.remove('show');
  const choice=$('createChoiceModal');if(choice)choice.classList.add('show');
}
function openPhotoComposer(){
  $('createChoiceModal')?.classList.remove('show');
  $('createModal')?.classList.add('show');
  setTimeout(()=>$('postText')?.focus(),120);
}
function openTextOnlyComposer(){
  $('createChoiceModal')?.classList.remove('show');
  $('createModal')?.classList.add('show');
  if($('postFile'))$('postFile').value='';
  setTimeout(()=>$('postText')?.focus(),120);
}

/* Navegação: garante que o separador Conversas abre sempre a caixa de entrada. */
const zyraGoV518 = window.go;
window.go = function(id,el){
  document.querySelectorAll('.screen').forEach(screen=>screen.classList.toggle('active',screen.id===id));
  document.querySelectorAll('.tab,.navbtn,.zyraMini').forEach(btn=>{
    const target=btn.dataset.screen || ((btn.getAttribute('onclick')||'').match(/go\(['"]([^'"]+)/)||[])[1];
    btn.classList.toggle('active',target===id);
  });
  if(el && !el.dataset.screen)el.classList.add('active');
  window.scrollTo({top:0,behavior:'smooth'});
  if(id==='messages'){
    const list=$('chatList'),thread=$('chatThread');
    if(!activeChatId){
      if(thread)thread.style.display='none';
      if(list)list.style.display='block';
      loadChats();
    }else{
      if(thread && thread.style.display==='none' && list)list.style.display='block';
    }
  }
  if(id==='profile')renderProfile();
  if(id==='publicProfile' && window.zyraViewedProfileId) { /* perfil público já carregado */ }
  if(id==='saved')renderSaved();
  if(id==='friends')loadFriends();
  if(id==='home')loadSocialFeed();
  if(id==='alerts')loadNotifications();
  if(id==='stats')openZYRAAdmin();
  if(id==='groups')loadZYRAGroups();
  if(id==='market')loadZYRAMarket?.();
  if(id==='events')loadZYRAEvents?.();
};

/* Um toque na própria fotografia abre o próprio perfil, não o perfil público. */
const zyraViewUserProfileV518 = window.viewUserProfile;
window.viewUserProfile = async function(id){
  const target=Number(id||0),own=Number(currentUser?.id||0);
  if(target && own && target===own){go('profile');return;}
  window.zyraViewedProfileId=target;
  if(typeof zyraViewUserProfileV518==='function')return await zyraViewUserProfileV518(target);
};

/* Fotos das notas abrem o perfil do amigo; a nota própria abre o perfil e o + edita a nota. */
const zyraRenderChatNotesV518 = window.renderChatNotes;
window.renderChatNotes = function(chats){
  const rail=$('chatNotesRail');if(!rail)return;
  const own=localStorage.getItem(chatNoteKey())||'';
  const avatar=data.avatar||currentUser?.avatar||'';
  const ownFace=avatar?`<img src="${avatar}" alt="">`:esc((currentUser?.name||'Z').slice(0,1).toUpperCase());
  rail.innerHTML=`<button class="note-person own-note" onclick="go('profile')"><span class="note-avatar-wrap"><span class="note-avatar">${ownFace}</span><i onclick="event.stopPropagation();editMyChatNote()">＋</i>${own?`<span class="note-bubble">${esc(own)}</span>`:''}</span><b>A tua nota</b></button>`+
    (chats||[]).filter(c=>c.name).slice(0,20).map(c=>`<button class="note-person friend-note" onclick="viewUserProfile(${Number(c.id)})"><span class="note-avatar-wrap"><span class="note-avatar">${c.avatar?`<img src="${c.avatar}" alt="">`:esc((c.name||'Z').slice(0,1).toUpperCase())}</span></span><b>${esc(c.name||'Amigo')}</b></button>`).join('');
};

/* Recupera os botões de interação e o menu ⋮ em cada publicação, também no perfil. */
const zyraSocialPostCardV518 = window.socialPostCard;
window.socialPostCard = function(p){
  let html=zyraSocialPostCardV518(p);
  const menu=`<button class="post-menu-trigger" aria-label="Mais opções da publicação" title="Mais opções" onclick="togglePostMenu(event,${Number(p.id)})">⋮</button><div class="post-menu" id="post-menu-${Number(p.id)}"><button onclick="saveSocialPost(${Number(p.id)},this)">☆ Guardar publicação</button><button onclick="copySocialPostLink(${Number(p.id)})">🔗 Copiar ligação</button>${Number(currentUser?.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${Number(p.id)})">✎ Editar publicação</button><button class="danger" onclick="deleteSocialPost(${Number(p.id)})">⌫ Apagar publicação</button>`:`<button onclick="reportSocialPost(${Number(p.id)})">⚑ Denunciar publicação</button><button class="danger" onclick="blockSocialPostAuthor(${Number(p.owner_id)})">⊘ Bloquear utilizador</button>`}</div>`;
  if(!html.includes('post-menu-trigger')){
    html=html.replace('</button></div><p class="posttext">','</button>'+menu+'</div><p class="posttext">');
  }
  html=html.replace('>▢ Comentar</button>','><span class="zyra-action-icon">💬</span>Comentar</button>');
  html=html.replace('>↗ Partilhar</button>','><span class="zyra-action-icon">↗</span>Partilhar</button>');
  html=html.replace('>＋ Reações</button>','><span class="zyra-action-icon">😊</span>Reações</button>');
  html=html.replace('<div class="post-owner-tools">','<div class="post-owner-tools" style="display:none">');
  return html;
};

/* Evita que o toque no avatar seja interceptado por botões vizinhos do cartão. */
document.addEventListener('click',ev=>{
  const avatarLink=ev.target.closest('.post-user-link');
  if(avatarLink)ev.stopPropagation();
});
</script>
</body></html>""",1)


# V5.22: HTML atualizado sobre a base integral V5.18; autenticação e API preservadas.
HTML = '<!doctype html>\n<html lang="pt">\n<head>\n<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="theme-color" content="#08040e"><title>ZYRA — V5.23.40</title>\n<style>\n:root{--bg:#08040e;--panel:#180e23;--panel2:#21132f;--line:#49235f;--purple:#8b20ff;--pink:#ed35c7;--txt:#fff;--muted:#bdaaca;--glow:0 0 18px #a52cff55}\n*{box-sizing:border-box}html,body{margin:0;min-height:100%;background:var(--bg);color:var(--txt);font-family:system-ui,Arial,sans-serif}body{padding-bottom:86px}.app{max-width:760px;margin:auto;min-height:100vh;background:radial-gradient(ellipse at 50% -15%,#36104d 0,transparent 43%),#08040e}\nbutton,input,textarea,select{font:inherit}button{cursor:pointer;color:inherit}.top{position:sticky;top:0;z-index:10;background:#09040ef2;backdrop-filter:blur(15px);padding:12px 15px 7px;border-bottom:1px solid #281438}.topline{display:flex;align-items:center;justify-content:space-between;gap:10px}.brand{display:flex;align-items:center;gap:10px}.logo{width:48px;height:48px;border-radius:15px;background:linear-gradient(135deg,#781cff,#f02bc4);display:grid;place-items:center;font-weight:950;font-size:36px;font-style:italic;box-shadow:var(--glow)}.brand h1{font-size:25px;letter-spacing:1px;margin:0}.brand small{display:block;color:#d8c6e8;font-size:12px}.topactions{display:flex;gap:8px}.round{width:43px;height:43px;border-radius:50%;background:linear-gradient(135deg,#791aff,#e82bc4);font-size:25px;border:0;box-shadow:var(--glow)}.tabs{display:flex;justify-content:space-between;margin-top:12px}.tab{flex:1;background:none;color:#c65bff;font-size:23px;padding:7px 0;border-bottom:3px solid transparent}.tab.active{color:white;border-color:#ee32d0;text-shadow:0 0 12px #d02cff}.screen{display:none;padding:14px 12px}.screen.active{display:block}.composer{display:flex;align-items:center;gap:9px;background:#171020;border:1px solid #40234f;border-radius:20px;padding:10px;margin-bottom:14px}.avatar{width:45px;height:45px;flex:0 0 45px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#751aff,#ed36c8);font-weight:800;border:2px solid #bd4aff;overflow:hidden}.avatar img{width:100%;height:100%;object-fit:cover}.composer input{min-width:0;flex:1;background:#29202f;border:1px solid #584267;color:white;border-radius:28px;padding:13px 14px;outline:none}.pill,.primary{border:0;border-radius:25px;padding:11px 15px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:750;white-space:nowrap}.stories{display:flex;gap:10px;overflow-x:auto;padding:3px 1px 14px;scrollbar-width:none}.story{width:112px;height:164px;flex:0 0 112px;border-radius:18px;border:1px solid #8c3ab0;overflow:hidden;position:relative;background:linear-gradient(145deg,#6a24a3,#ec4fc7 55%,#181020);background-size:cover;background-position:center}.story:nth-child(3){background-image:linear-gradient(145deg,#2689c8,#201c55)}.story:nth-child(4){background-image:linear-gradient(145deg,#a86a40,#22162c)}.story:after{content:"";position:absolute;inset:35% 0 0;background:linear-gradient(transparent,#000b)}.story strong{position:absolute;z-index:1;left:9px;bottom:10px;font-size:13px;text-shadow:0 1px 5px #000}.story .count{position:absolute;z-index:2;top:8px;left:8px;background:#8e24ff;padding:4px 8px;border-radius:7px;font-weight:bold}.post{background:linear-gradient(145deg,#1d1029,#100a19);border:1px solid #5b287b;border-radius:21px;overflow:hidden;margin:4px 0 16px;box-shadow:0 5px 18px #0006}.posthead{display:flex;align-items:center;gap:10px;padding:12px}.posthead .meta{flex:1;min-width:0}.posthead b{font-size:15px}.muted{color:var(--muted);font-size:12px;margin-top:3px}.dots{background:none;border:0;font-size:21px;color:#d3b4e7}.posttext{font-size:15px;line-height:1.45;margin:0;padding:0 14px 13px;white-space:pre-wrap}.postimg{width:100%;min-height:205px;max-height:430px;object-fit:cover;display:block;background:linear-gradient(135deg,#49205e,#a53c9a,#21132d)}.postplaceholder{height:220px;display:grid;place-items:center;text-align:center;padding:20px;background:linear-gradient(135deg,#49205e,#a53c9a,#21132d);font-weight:800;font-size:21px}.postactions{display:flex;justify-content:space-around;gap:2px;padding:10px 3px;border-top:1px solid #432254;color:#d7c3e7;font-size:12px}.postactions button{background:none;border:0;padding:6px 2px}.postactions button.on{color:#ff55d7}.comments{padding:8px 13px;border-top:1px solid #432254}.commentline{font-size:13px;padding:5px 0;color:#e8d9f2}.commentform{display:flex;gap:7px}.commentform input{flex:1;min-width:0;background:#100a18;color:white;border:1px solid #533765;border-radius:20px;padding:9px 12px}.commentform button{background:#7620ce;border:0;border-radius:18px;padding:7px 12px}.bottom{position:fixed;z-index:12;bottom:0;left:0;right:0;max-width:760px;margin:auto;padding:8px 5px calc(8px + env(safe-area-inset-bottom));background:#170d22f5;border:1px solid #6a2a88;border-bottom:0;border-radius:22px 22px 0 0;display:flex;justify-content:space-around;align-items:center;box-shadow:0 -6px 25px #0008}.navbtn{background:none;border:0;color:#c8b0dc;display:flex;flex-direction:column;align-items:center;gap:3px;font-size:11px;min-width:48px}.navbtn span{font-size:22px}.navbtn.active{color:#ed45df}.createNav{width:58px;height:58px;border-radius:50%;font-size:34px;background:linear-gradient(135deg,#7e1cff,#ee2bc4);box-shadow:var(--glow);margin-top:-24px;border:0}.title{font-size:25px;margin:7px 4px 16px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:11px}.tile{min-height:124px;border-radius:20px;padding:16px;background:linear-gradient(145deg,#251535,#160d20);border:1px solid #412451;text-align:left}.tile .ico{display:block;font-size:30px;color:#c044ff;margin-bottom:11px}.tile b{font-size:16px}.profilecover{height:150px;border-radius:19px;background:linear-gradient(120deg,#330d54,#8b20ff,#ed39c5);background-size:cover;background-position:center;margin-bottom:-40px}.profilehead{display:flex;align-items:flex-end;gap:14px;padding:0 14px 14px;min-width:0}.profilehead .avatar{width:88px;height:88px;flex:0 0 88px;font-size:26px;border:4px solid #170d22;box-shadow:0 4px 18px #0008}.profilehead>div{min-width:0;flex:1;padding-bottom:7px}.profilehead h2{margin:0 0 6px;font-size:clamp(21px,6vw,29px);line-height:1.15;overflow-wrap:anywhere}.profile-info-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:12px 0}.profile-info-chip{background:#291638;border:1px solid #4b2a60;border-radius:12px;padding:9px 10px;min-width:0}.profile-info-chip b{display:block;font-size:11px;color:#c9a9dc;margin-bottom:3px}.profile-info-chip span{display:block;overflow-wrap:anywhere;font-size:13px}.profiletabs{gap:4px;overflow-x:auto;justify-content:flex-start}.profiletabs button{padding:9px 13px;border-radius:18px;white-space:nowrap}.profiletabs button.active{background:linear-gradient(100deg,#801bff,#e52ac5);color:white}.card{background:#1b1028;border:1px solid #54276f;border-radius:18px;padding:15px;margin:11px 0}.profiletabs{display:flex;justify-content:space-around;color:#d5bce8;padding:13px 0;border-bottom:1px solid #47235e}.profiletabs button{background:none;border:0;color:inherit}.rowline{display:flex;align-items:center;gap:12px;padding:13px 4px;border-bottom:1px solid #382044}.rowline:last-child{border:0}.rowline .ico{font-size:22px;color:#cb45ff;width:30px}.field{width:100%;padding:12px 13px;border:1px solid #604071;background:#100a18;color:white;border-radius:13px;margin:6px 0;outline:none}.empty{padding:32px 15px;text-align:center;color:#c9b3dc;background:#1a1025;border:1px solid #422451;border-radius:18px}.modalback{position:fixed;inset:0;z-index:30;background:#000b;display:none;align-items:flex-end;justify-content:center}.modalback.show{display:flex}.modal{width:min(100%,620px);max-height:90vh;overflow:auto;background:#1a1025;border:1px solid #71338e;border-radius:24px 24px 0 0;padding:19px 16px calc(23px + env(safe-area-inset-bottom));box-shadow:0 0 30px #000}.modal h2{margin:0 0 12px}.modal textarea{min-height:105px;resize:vertical}.modalactions{display:flex;gap:9px;margin-top:9px}.modalactions button{flex:1;padding:12px;border-radius:14px;background:#392348;border:0}.modalactions .primary{background:linear-gradient(100deg,#801bff,#e52ac5)}.badge{background:#e91e63;border-radius:20px;padding:2px 6px;font-size:10px}.storyviewer{height:65vh;border-radius:18px;background:linear-gradient(145deg,#6b20bd,#e832bf);display:grid;place-items:center;font-size:25px;font-weight:800;text-align:center;padding:25px}.small{font-size:12px;color:var(--muted)}.actions{display:flex;gap:8px;flex-wrap:wrap}.actions button{background:#352044;border:1px solid #58316f;border-radius:12px;padding:10px}.toggle{accent-color:#b22bff}\n@media(min-width:650px){.screen{padding:20px}.postimg{max-height:480px}.grid{grid-template-columns:repeat(3,1fr)}.story{width:125px;flex-basis:125px}}\n\n.svgicon{width:25px;height:25px;display:block;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto}\n.tabs{gap:4px;margin-top:12px;align-items:center;border:0}.tab{appearance:none;-webkit-appearance:none;position:relative;display:grid;place-items:center;min-height:43px;padding:7px 0;color:#f5eaff;background:transparent;border:0!important;border-radius:0;box-shadow:none;outline:0}.tab .svgicon{width:27px;height:27px}.tab.active{color:#d65aff;border:0!important;box-shadow:none;text-shadow:0 0 12px #c44cff}.tab.active:after{content:\'\';position:absolute;bottom:-1px;left:22%;right:22%;height:3px;border-radius:4px;background:linear-gradient(90deg,#8b20ff,#ed35c7);box-shadow:0 0 10px #d22bff}\n.notify{position:absolute;top:-1px;right:calc(50% - 25px);min-width:19px;height:19px;padding:0 5px;border-radius:20px;background:#ed234e;color:white;font-size:10px;font-style:normal;font-weight:800;display:grid;place-items:center;border:1px solid #170d22}.notify.wide{min-width:30px}\n.photoBtn{display:flex;align-items:center;gap:7px;padding:10px 14px}.photoBtn .svgicon{width:20px;height:20px}\n.bottom{left:10px;right:10px;bottom:9px;width:auto;max-width:680px;margin:auto;padding:9px 10px calc(9px + env(safe-area-inset-bottom));border:1px solid #343039;border-radius:42px;background:rgba(39,38,42,.96);backdrop-filter:blur(18px);display:flex;justify-content:space-between;gap:5px;align-items:center;box-shadow:0 9px 30px #0009}\n.zyraMini{width:49px;height:49px;flex:0 0 49px;border:0;border-radius:50%;background:#343238;color:#c55aff;font-size:31px;font-weight:950;font-style:italic}.zyraMini.active{background:linear-gradient(135deg,#8424ff,#df3bc8);color:#fff;box-shadow:0 0 17px #a22cff55}\n.navbtn{position:relative;min-width:0;flex:1;min-height:54px;border:0;border-radius:20px;color:#f2edf5;justify-content:center;gap:5px;font-size:11px;padding:5px 2px}.navbtn .svgicon{width:25px;height:25px}.navbtn small{font-size:11px;line-height:1.1}\n.navbtn.active{background:linear-gradient(135deg,#8424ff,#df3bc8);color:white;box-shadow:0 0 17px #a22cff55}\n.navbtn.createNav{flex:0 0 54px;width:54px;height:54px;min-height:54px;margin:0;border-radius:50%;background:linear-gradient(135deg,#8522ff,#e735c8);color:white;box-shadow:0 0 18px #a52cff77}.navbtn.createNav .svgicon{width:31px;height:31px}\n.dot{position:absolute;top:7px;right:calc(50% - 19px);width:9px;height:9px;border-radius:50%;background:#ed244e}.ico .svgicon{width:34px;height:34px;stroke-width:2.1;color:#c44cff}\nbody{padding-bottom:105px}\n@media(max-width:370px){.bottom{left:5px;right:5px;padding-left:6px;padding-right:6px}.zyraMini{width:42px;height:42px;flex-basis:42px}.navbtn{border-radius:15px}.navbtn small{font-size:10px}.navbtn.createNav{flex-basis:48px;width:48px;height:48px;min-height:48px}}\n\n\n.account-tools-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:8px 0 4px}\n.account-tool{min-height:145px;border:1px solid #35213f;border-radius:19px;background:linear-gradient(145deg,#21132e,#190f23);padding:14px 12px;text-align:left;display:flex;flex-direction:column;align-items:flex-start;gap:9px}\n.account-tool:active{transform:scale(.985);border-color:#a33cff}\n.account-tool .tool-icon{font-size:29px;line-height:1;color:#d04cff;text-shadow:0 0 12px #b42cff66}\n.account-tool b{font-size:16px;color:#fff}\n.account-tool small{font-size:12px;line-height:1.35;color:#bdaaca}\nbody.zyra-light .account-tool{background:#fff;border-color:#dfc9eb}\nbody.zyra-light .account-tool b{color:#21132d}\nbody.zyra-light .account-tool small{color:#715d80}\n\n.settings-group{background:#160d20;border:1px solid #382044;border-radius:17px;margin:12px 0;padding:8px 13px}\n.settings-group h3{font-size:14px;color:#d65aff;margin:7px 3px 5px}\n.setting-row{width:100%;display:flex;align-items:center;gap:12px;padding:13px 3px;background:transparent;border:0;border-bottom:1px solid #302039;color:#fff;text-align:left;min-height:58px}\n.setting-row:last-child{border-bottom:0}\n.setting-row>span:nth-child(2){flex:1;min-width:0}\n.setting-row b{display:block;font-size:14px;font-weight:650}\n.setting-row small{display:block;color:#bdaaca;font-size:11px;margin-top:3px;line-height:1.35}\n.setting-icon{width:31px;flex:0 0 31px;text-align:center;color:#d04cff;font-size:22px}\n.chev{font-size:24px;color:#bdaaca}\n.setting-select{max-width:125px;background:#2a1937;color:white;border:1px solid #58316f;border-radius:10px;padding:8px;font-size:12px}\n.settings-intro{background:linear-gradient(120deg,#251238,#35134a);border-color:#6b2b8b}\n.settings-foot{text-align:center;color:#c34cff;padding:14px;font-size:13px}\n.danger-row b,.danger-row .setting-icon{color:#ff7897}\n\n\nbody.zyra-light{--bg:#f5effa;--txt:#21132d;--muted:#715d80;background:#f5effa;color:#21132d}\nbody.zyra-light .app{background:#f5effa}\nbody.zyra-light .top{background:#f7f0fcf2}\nbody.zyra-light .post,body.zyra-light .card,body.zyra-light .settings-group{background:#fff;color:#21132d}\nbody.zyra-light .bottom{background:rgba(245,239,250,.97)}\nbody.zyra-light .setting-row{color:#21132d}\nbody.zyra-light .setting-row small{color:#715d80}\nbody.zyra-light .composer{background:#fff}\nbody.zyra-light .composer input{background:#f1eaf6;color:#21132d}\n\n\n.db-status{position:fixed;right:12px;bottom:94px;z-index:30;padding:5px 9px;border-radius:14px;background:#21132f;border:1px solid #57316c;color:#d8b4fe;font-size:10px;opacity:.9}\n\n\n.app{display:none}.app.authenticated{display:block}\n.auth-screen{position:fixed;inset:0;z-index:100;background:radial-gradient(ellipse at 50% 0%,#35104d 0,transparent 48%),#08040e;display:flex;align-items:center;justify-content:center;padding:22px;overflow:auto}\n.auth-card{width:min(100%,430px);background:linear-gradient(145deg,#21112f,#110a19);border:1px solid #653080;border-radius:27px;padding:25px 21px;box-shadow:0 0 35px #a52cff30}\n.auth-brand{display:flex;align-items:center;justify-content:center;gap:12px;margin:4px 0 22px}\n.auth-logo{width:62px;height:62px;border-radius:19px;background:linear-gradient(135deg,#781cff,#f02bc4);display:grid;place-items:center;font-weight:950;font-size:46px;font-style:italic;box-shadow:var(--glow)}\n.auth-brand h1{font-size:30px;margin:0;letter-spacing:1px}.auth-brand small{color:#d8c6e8}\n.auth-card h2{font-size:23px;margin:9px 0 5px;text-align:center}.auth-sub{color:#c8b3d9;text-align:center;font-size:13px;margin:0 0 18px}\n.auth-input{width:100%;padding:14px 15px;margin:6px 0;border:1px solid #604071;background:#100a18;color:#fff;border-radius:14px;outline:none}\n.auth-input:focus{border-color:#d34bff;box-shadow:0 0 0 2px #a52cff30}\n.auth-submit{width:100%;padding:14px;border:0;border-radius:15px;margin-top:12px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:800;color:#fff}\n.auth-switch{display:block;width:100%;margin-top:15px;background:transparent;border:0;color:#d86aff;padding:10px}\n.auth-error{min-height:18px;color:#ff8dbb;font-size:12px;text-align:center;margin-top:9px}\n.auth-foot{text-align:center;color:#9f8aaf;font-size:11px;margin:17px 0 0}\n\n\n.avatarTap{border:2px solid #a84cff;cursor:pointer}.nameLink{background:none;border:0;color:#fff;font-weight:750;padding:0;text-align:left}.miniAction{background:#352044;border:1px solid #653080;color:#ead8f5;border-radius:12px;padding:8px 10px;font-size:12px}.chatThread{background:#160d20;border:1px solid #54276f;border-radius:18px;overflow:hidden}.chatHead{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:12px;border-bottom:1px solid #48245d}.messageList{height:55vh;min-height:280px;max-height:600px;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:9px}.bubble{max-width:82%;padding:10px 13px;border-radius:17px;background:#30203d;align-self:flex-start;overflow-wrap:anywhere}.bubble.mine{align-self:flex-end;background:linear-gradient(130deg,#7620e8,#c52bbd)}.bubble small{display:block;font-size:10px;opacity:.75;margin-top:4px;text-align:right}.sendMessage{display:flex;gap:7px;align-items:center;padding:9px;border-top:1px solid #48245d}.sendMessage .field{margin:0;min-width:0}.profilePost{margin-top:10px}.body.zyra-light .nameLink{color:#21132d}\n.attachMessage{border:1px solid #63317c;border-radius:13px;min-width:42px;height:42px;font-size:23px;color:#df8cff;background:#281638}.logout-group{border-color:#71304b;background:linear-gradient(145deg,#21101f,#170d20)}.danger-row{color:#ff9ab2!important}.danger-row .setting-icon,.danger-row b{color:#ff7897!important}.message-photo{display:block;max-width:min(230px,68vw);max-height:280px;object-fit:cover;border-radius:12px;margin:2px 0 5px}.message-status{display:block;font-size:10px;opacity:.78;text-align:right;margin-top:4px}\n.reaction-bar{display:flex;justify-content:space-around;align-items:center;gap:4px;padding:9px 5px;border-top:1px solid #432254;flex-wrap:wrap}\n.reaction-btn{display:flex;align-items:center;justify-content:center;gap:4px;min-width:42px;padding:7px 8px;border:1px solid transparent;border-radius:14px;background:#24152f;color:#fff}\n.reaction-btn span{font-size:19px;line-height:1.1}.reaction-btn small{font-size:11px;color:#d9c5e6}\n.reaction-btn.on{border-color:#d34bff;background:#47205e;box-shadow:0 0 10px #a52cff55}\nbody.zyra-light .reaction-btn{background:#f1e7f8;color:#21132d}body.zyra-light .reaction-btn.on{background:#ead3fa;border-color:#a34bd2}\n\n.zyra-engagement{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 14px;color:#cbb8d9;font-size:12px;min-height:34px}\n.zyra-reaction-summary{display:flex;align-items:center;gap:3px}.zyra-reaction-summary>span:not(.zyra-engagement-count){font-size:16px;filter:drop-shadow(0 1px 3px #0008)}.zyra-engagement-count{margin-left:4px;color:#d9c6e5}\n.zyra-post-actions{display:flex;align-items:center;justify-content:space-around;gap:0;padding:7px 5px;border-top:1px solid #432254;border-bottom:1px solid #432254;font-size:13px}\n.zyra-post-actions button{flex:1;min-height:40px;border-radius:12px;color:#d9c8e6;font-weight:650;white-space:nowrap}\n.zyra-post-actions button.on{color:#ed58dc;background:#54206455}.zyra-action-icon{font-size:18px;margin-right:4px;vertical-align:-1px}\n.zyra-post-actions .zyra-picker-toggle{flex:0 0 27px;min-width:27px;color:#bdaaca;font-size:17px}\n.zyra-reaction-picker{display:flex;justify-content:space-around;gap:5px;padding:9px 12px;background:linear-gradient(90deg,#1a1026,#291338,#1a1026);border-top:1px solid #432254}\n.zyra-reaction-choice{border:0;background:#342044;border-radius:50%;width:39px;height:39px;font-size:22px;box-shadow:0 2px 8px #0005}\n.zyra-reaction-choice:active{transform:scale(1.16)}\n\n/* V5.3 — correção da estrutura do cartão de publicação */\n.posthead{display:flex;align-items:center;width:100%;min-width:0}\n.post-user-link{width:100%;max-width:100%;min-width:0}\n.posttext{display:block;width:100%;min-width:0;overflow-wrap:anywhere}\n.postimg{display:block;width:100%;height:auto;max-width:100%;min-width:0;object-fit:contain}\n.postplaceholder{display:grid;width:100%;min-width:0}\n.zyra-engagement{display:flex;width:100%;min-width:0}\n.zyra-post-actions{display:flex;width:100%;min-width:0}\n/* V5.2 — acabamento visual das interações, mensagens e perfil */\n.zyra-post-actions{padding:9px 8px;gap:7px}.zyra-post-actions button{display:flex;align-items:center;justify-content:center;gap:7px;min-height:47px;border:1px solid #59316f;background:linear-gradient(145deg,#251331,#1a1024);border-radius:15px;font-size:13px;transition:transform .15s,border-color .15s}.zyra-post-actions button:active{transform:scale(.97)}.zyra-post-actions .zyra-picker-toggle{flex:0 0 42px;min-width:42px;color:#e7b8ff;font-size:19px}.zyra-action-icon{width:21px;height:21px;display:inline-flex;align-items:center;justify-content:center;margin:0}.zyra-action-icon svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}.post-user-link{display:flex;align-items:center;gap:10px;min-width:0;flex:1;background:none;border:0;padding:0;text-align:left;color:inherit}.post-user-link .meta{min-width:0}.post-user-link b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.session-card{padding:20px;border:1px solid #63317c;border-radius:23px;background:linear-gradient(145deg,#21102f,#160d21);box-shadow:0 8px 24px #0005}.session-card-head{display:flex;align-items:center;gap:11px;margin-bottom:10px}.session-card-icon{width:46px;height:46px;border-radius:15px;display:grid;place-items:center;background:linear-gradient(135deg,#7d1cff,#e52bc5);font-size:23px;box-shadow:0 0 18px #a52cff55}.session-card p{color:#cbb8d9;font-size:14px;line-height:1.5;margin:8px 0 18px}.session-end{width:100%;min-height:55px;border:0;border-radius:18px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:800;font-size:17px;box-shadow:0 6px 20px #9a27ff45}.chat-topline{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:15px}.chat-topline .title{margin:0}.chat-top-actions{display:flex;gap:8px}.chat-top-actions button{width:42px;height:42px;border-radius:50%;border:1px solid #71358e;background:#241331;color:#e9c8ff;font-size:20px}.chatRow{width:100%;min-height:86px;margin:7px 0;padding:11px 13px;border:1px solid #422451;border-radius:22px;background:linear-gradient(120deg,#1b1029,#130b1d);box-shadow:0 4px 13px #0004;text-align:left;display:flex;align-items:center;gap:12px}.chatRow .avatar{width:54px;height:54px;flex-basis:54px;font-size:19px;border:2px solid #a43bdb;box-shadow:0 0 12px #9425dc33}.chatRow-main{flex:1;min-width:0}.chatRow-name{display:flex;align-items:center;justify-content:space-between;gap:7px}.chatRow-name b{font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.chatRow-time{font-size:11px;color:#ad96bf;white-space:nowrap}.chatRow-preview{display:block;margin-top:5px;color:#bca9cc;font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.chatRow-end{display:flex;flex-direction:column;align-items:flex-end;gap:8px}.chat-unread{min-width:21px;height:21px;padding:0 6px;border-radius:20px;background:linear-gradient(135deg,#8b20ff,#ed35c7);display:grid;place-items:center;font-size:11px;font-weight:800}.chatAvatarPhoto{width:100%;height:100%;object-fit:cover}.chatRow:active{border-color:#bd55f0;transform:scale(.99)}@media(max-width:390px){.zyra-post-actions{gap:4px}.zyra-post-actions button{font-size:11px;gap:4px}.chatRow{padding:9px;gap:9px}}\n\n/* V5.4 — tema claro suave, com contraste e identidade ZYRA */\nbody.zyra-light,body.zyra-light html{background:#f3eef8;color:#24152f}\nbody.zyra-light .app{background:radial-gradient(ellipse at 50% -15%,#ead7fb 0,transparent 46%),#f5f0f8;color:#24152f}\nbody.zyra-light .top{background:rgba(250,247,253,.96);border-bottom-color:#e1d3eb}\nbody.zyra-light .brand h1{color:#24152f}body.zyra-light .brand small{color:#725d80}\nbody.zyra-light .tab{color:#77528e}body.zyra-light .tab.active{color:#8b20d9}\nbody.zyra-light .composer{background:#fff;border-color:#d9c7e6;box-shadow:0 4px 16px #4c236411}\nbody.zyra-light .composer input{background:#f5f0f8;color:#24152f;border-color:#d6c5e2}\nbody.zyra-light .post{background:#fff;color:#24152f;border-color:#ddc9e9;box-shadow:0 5px 18px #4b246014}\nbody.zyra-light .posthead,body.zyra-light .posttext{color:#24152f}\nbody.zyra-light .muted,body.zyra-light .small{color:#756381}\nbody.zyra-light .postactions{border-color:#eadff0;color:#574568}\nbody.zyra-light .postactions button{color:#59466a}\nbody.zyra-light .zyra-post-actions button{background:#f8f3fb;border-color:#e2d3ec;color:#59466a}\nbody.zyra-light .zyra-post-actions button.on{background:#f1e2fb;color:#a322c9;border-color:#d5a9eb}\nbody.zyra-light .zyra-engagement{color:#665374}\nbody.zyra-light .zyra-engagement-count{color:#665374}\nbody.zyra-light .zyra-reaction-picker{background:#f8f2fc;border-color:#e7d9ef}\nbody.zyra-light .zyra-reaction-choice{background:#eee2f7;color:#352044;box-shadow:0 2px 7px #44205018}\nbody.zyra-light .reaction-btn{background:#f1e7f8;color:#352044}\nbody.zyra-light .reaction-btn.on{background:#ead3fa;border-color:#a34bd2}\nbody.zyra-light .bottom{background:rgba(255,255,255,.96);border-color:#dfd1e8;box-shadow:0 -5px 24px #43204c18}\nbody.zyra-light .navbtn{color:#655274}body.zyra-light .navbtn.active{color:#a322d2}\nbody.zyra-light .card,body.zyra-light .settings-group,body.zyra-light .tile{background:#fff;color:#24152f;border-color:#dfd1e8;box-shadow:0 4px 14px #43204c0b}\nbody.zyra-light .settings-group h3{color:#9229c8}\nbody.zyra-light .setting-row{color:#24152f;border-color:#eee5f3}\nbody.zyra-light .setting-row small{color:#756381}\nbody.zyra-light .setting-icon,body.zyra-light .rowline .ico{color:#9b35d2}\nbody.zyra-light .profiletabs{color:#60466e;border-color:#e6d9ee}\nbody.zyra-light .profiletabs button{color:#60466e}\nbody.zyra-light .field,body.zyra-light .commentform input{background:#f7f2fa;color:#24152f;border-color:#d9c9e5}\nbody.zyra-light .comments{border-color:#eadff0}\nbody.zyra-light .commentline{color:#352044}\nbody.zyra-light .empty{background:#fff;color:#695578;border-color:#dfd1e8}\nbody.zyra-light .chatRow,body.zyra-light .chatThread{background:#fff;color:#24152f;border-color:#dfd1e8}\nbody.zyra-light .chatRow-preview{color:#756381}body.zyra-light .chatRow-time{color:#806d8c}\nbody.zyra-light .chatHead,body.zyra-light .sendMessage{border-color:#eadff0}\nbody.zyra-light .bubble{background:#eee5f4;color:#24152f}\nbody.zyra-light .bubble.mine{background:linear-gradient(130deg,#8b20ff,#d735c4);color:#fff}\nbody.zyra-light .modal{background:#fff;color:#24152f;border-color:#d9c5e7}\nbody.zyra-light .modalactions button{background:#eee5f4;color:#352044}\nbody.zyra-light .auth-screen{background:radial-gradient(ellipse at 50% 0%,#ead7fb 0,transparent 48%),#f5f0f8}\nbody.zyra-light .auth-card{background:#fff;color:#24152f;border-color:#dfd1e8}\nbody.zyra-light .auth-brand h1{color:#24152f}body.zyra-light .auth-brand small,body.zyra-light .auth-sub{color:#756381}\nbody.zyra-light .auth-input{background:#f7f2fa;color:#24152f;border-color:#d9c9e5}\nbody.zyra-light .auth-switch{color:#9229c8}\nbody.zyra-light .session-card{background:#fff;color:#24152f;border-color:#dfd1e8}\nbody.zyra-light .session-card p{color:#756381}\nbody.zyra-light .logout-group{background:#fff4f7;border-color:#f0c9d7}\nbody.zyra-light .nameLink{color:#24152f}\nbody.zyra-light .db-status{background:#fff;color:#6e4d80;border-color:#dfd1e8}\n\n.confirm-modal{border-radius:24px 24px 0 0}.danger-confirm{background:linear-gradient(100deg,#b4234b,#e44d79)!important;color:#fff!important}.profile-settings-card .rowline{align-items:center}.profile-settings-card .setting-row{margin-top:8px}\nbody.zyra-light .confirm-modal{background:#fff;color:#24152f}\n/* V5.5 icon-only actions and improved profile/search */\n.zyra-post-actions>button{min-width:54px;min-height:48px;display:inline-flex;align-items:center;justify-content:center;padding:10px 14px;border-radius:15px}.zyra-post-actions .zyra-action-icon{display:inline-flex;align-items:center;justify-content:center;font-size:23px;line-height:1}.zyra-post-actions .zyra-action-icon svg{width:23px;height:23px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.zyra-post-actions .zyra-picker-toggle{font-size:21px;color:#e5b5ff}.people-result-avatar{width:58px;height:58px;min-width:58px;border-radius:50%;overflow:hidden;border:2px solid #bd48ff;background:linear-gradient(135deg,#8b20ff,#ed39c5);display:flex;align-items:center;justify-content:center;color:white;font-weight:800;font-size:22px;padding:0}.people-result-avatar img{width:100%;height:100%;object-fit:cover}.public-profile-hero{padding:0 0 12px}.public-profile-hero .profilecover{height:175px;margin-bottom:-42px;border-radius:20px}.public-profile-hero .profilehead{position:relative;align-items:flex-end;padding:0 16px 16px;gap:14px}.public-profile-hero .profilehead .avatar{width:94px;height:94px;flex-basis:94px;border:4px solid #1a1025;box-shadow:0 5px 18px #0007}.public-profile-stats{display:flex;gap:20px;flex-wrap:wrap;padding:10px 14px;color:#d9c6e5;font-size:13px}.public-profile-bio{font-size:15px;line-height:1.5}.public-profile-actions{display:flex;gap:9px;flex-wrap:wrap;margin-top:12px}.public-profile-tabs{display:flex;justify-content:space-around;border-bottom:1px solid #47235e;margin:12px 0}.public-profile-tabs button{background:none;border:0;color:#d9c6e5;padding:12px 8px;font-weight:700}\n\n/* V5.6 — refinamento global, reações compactas, alertas reais e perfil */\n:root{color-scheme:dark}\n.zyra-engagement{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 12px;color:#cbb8d9;font-size:12px;min-height:32px}\n.zyra-reaction-summary{display:flex;align-items:center;gap:3px;min-width:0}.zyra-reaction-summary>span:not(.zyra-engagement-count){font-size:17px;margin-right:-2px}.zyra-engagement-count{font-size:12px;margin-left:3px;color:#cbb8d9}\n.zyra-reaction-picker{justify-content:center;gap:3px;padding:5px 7px}.zyra-reaction-choice{width:35px;height:35px;flex:0 0 35px;font-size:21px;padding:0;border:1px solid #57306b}\n.zyra-post-actions{gap:3px;padding:5px 6px}.zyra-post-actions>button{min-width:0;min-height:40px;padding:6px 8px;border-radius:12px;flex:1}.zyra-post-actions .zyra-picker-toggle{flex:0 0 34px;min-width:34px;padding:4px}\n.post{margin:6px 0 14px}.posthead{padding:12px 13px}.posttext{padding:0 14px 12px}.postimg{max-height:520px;object-fit:contain;background:#09060d}\n.alerts-heading{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:4px 2px 14px}.alerts-heading .title{margin:0}.notification-list{display:grid;gap:8px}.notification-item{display:flex;align-items:center;gap:11px;padding:12px;border:1px solid #4c2b61;border-radius:17px;background:linear-gradient(120deg,#21132f,#160d21);text-align:left;width:100%;color:inherit}.notification-item.unread{border-color:#a344d0;background:linear-gradient(120deg,#321744,#1b1028)}.notification-icon{width:43px;height:43px;flex:0 0 43px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#8422ff,#df35c5);font-size:20px}.notification-copy{flex:1;min-width:0}.notification-copy b{font-size:13px}.notification-copy p{margin:3px 0 0;color:#c7b5d5;font-size:12px;line-height:1.35}.notification-copy small{display:block;color:#9d88ad;font-size:10px;margin-top:4px}.notification-dot{width:8px;height:8px;border-radius:50%;background:#ee3bc9;flex:0 0 8px}\n.profilecover{position:relative;overflow:hidden;border:1px solid #6e398a;box-shadow:0 7px 22px #0003}.profilehead{position:relative;z-index:1}.profilehead h2{font-size:22px}.profilehead .avatar{box-shadow:0 5px 18px #0007}.profile-summary-card{padding:16px}.profile-stats-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin:12px 0}.profile-stat{padding:10px 5px;text-align:center;border:1px solid #4e2c63;border-radius:13px;background:#ffffff08}.profile-stat b{display:block;font-size:17px}.profile-stat small{font-size:10px;color:var(--muted)}.profile-action-row{display:flex;gap:8px;flex-wrap:wrap}.profile-action-row button{flex:1;min-width:130px}\nbutton:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid #dc65ff;outline-offset:2px}.primary:disabled,button:disabled{opacity:.55;cursor:not-allowed}.screen{padding-top:16px}.title{letter-spacing:-.3px}.card,.tile,.post,.chatRow{transition:border-color .16s,box-shadow .16s}.empty{line-height:1.5}\n/* Modo claro lavanda: contraste consistente em todos os componentes */\nbody.zyra-light{background:#f2edf7;color:#24152f;color-scheme:light}\nbody.zyra-light .app{background:radial-gradient(ellipse at 50% -15%,#e7d6f4 0,transparent 48%),#f5f1f8;color:#24152f}\nbody.zyra-light .top{background:rgba(250,247,253,.97);border-color:#e1d5e9}body.zyra-light .brand small{color:#715f7e}\nbody.zyra-light .post,body.zyra-light .card,body.zyra-light .tile,body.zyra-light .composer,body.zyra-light .chatRow,body.zyra-light .notification-item{background:#fff;color:#281a32;border-color:#dfd2e8;box-shadow:0 4px 15px #43204c0c}\nbody.zyra-light .notification-item.unread{background:#f4eafb;border-color:#c99cdd}\nbody.zyra-light .notification-copy p{color:#665575}body.zyra-light .notification-copy small{color:#806d8c}\nbody.zyra-light .zyra-post-actions{border-color:#eadff0}body.zyra-light .zyra-post-actions>button{background:#f7f2fa;border-color:#e5d9ed;color:#59466a}\nbody.zyra-light .zyra-post-actions>button.on{background:#f0e1fa;border-color:#c99cde;color:#9229c8}\nbody.zyra-light .zyra-reaction-picker{background:#f8f3fb;border-color:#e7d9ef}body.zyra-light .zyra-reaction-choice{background:#fff;border-color:#e3d5eb}\nbody.zyra-light .zyra-engagement{color:#665374}body.zyra-light .profile-stat{background:#faf7fc;border-color:#e6d9ee}body.zyra-light .profile-stat small{color:#766483}\nbody.zyra-light .profiletabs{border-color:#e5d9ed}body.zyra-light .profiletabs button{color:#60466e}\nbody.zyra-light .bottom{background:rgba(255,255,255,.97);border-color:#dfd1e8}body.zyra-light .navbtn{color:#665575}body.zyra-light .navbtn.active{color:#9b2dcc}\nbody.zyra-light .field,body.zyra-light .commentform input,body.zyra-light .composer input{background:#f8f4fa;color:#24152f;border-color:#d9cbe3}\nbody.zyra-light .comments{border-color:#eadff0}body.zyra-light .commentline{color:#352044}body.zyra-light .muted,body.zyra-light .small{color:#756381}\nbody.zyra-light .modal{background:#fff;color:#24152f;border-color:#dfd1e8}body.zyra-light .modalactions button:not(.primary){background:#f0e8f5;color:#352044}\n@media(max-width:390px){.zyra-post-actions{gap:2px;padding:4px}.zyra-post-actions>button{min-height:38px;padding:5px}.zyra-post-actions .zyra-picker-toggle{flex-basis:30px;min-width:30px}.alerts-heading{align-items:flex-start}.alerts-heading .miniAction{font-size:10px;padding:7px}}\n/* V5.7 */\n.chatThread{background:#08060d;border:1px solid #45215e;border-radius:22px;overflow:hidden;box-shadow:0 8px 28px #0006}.chatHead{position:sticky;top:0;z-index:2;display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:10px;padding:12px;background:rgba(15,8,22,.97);border-bottom:1px solid #422050}.chatHead .chat-person{min-width:0;display:flex;align-items:center;gap:10px}.chatHead .chat-person-meta{min-width:0;display:flex;flex-direction:column;gap:2px}.chatHead .chat-person-meta b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.presence-label{font-size:11px;color:#aaa0b5}.presence-dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#85818b;margin-right:5px}.presence-dot.online{background:#27d980;box-shadow:0 0 8px #27d98088}.messageList{height:calc(100dvh - 255px);min-height:320px;max-height:680px;padding:14px 12px 20px;gap:10px;background:radial-gradient(ellipse at 50% 100%,#25103633,transparent 55%),#08060d}.bubble{max-width:82%;padding:10px 13px;border-radius:18px 18px 18px 5px;background:#21192b;color:#f6effa;box-shadow:0 2px 7px #0004;font-size:14px;line-height:1.4}.bubble.mine{border-radius:18px 18px 5px 18px;background:linear-gradient(125deg,#7119df,#c522c5);color:white}.bubble small{font-size:10px;opacity:.72}.sendMessage{display:flex;gap:7px;align-items:center;padding:9px;background:#100a17;border-top:1px solid #422050}.sendMessage .field{height:45px;border-radius:25px;background:#21172a;border-color:#4c315d;padding:10px 14px}.sendMessage .primary{height:45px;width:45px;min-width:45px;padding:0;border-radius:50%;font-size:20px}.attachMessage{border:0;border-radius:50%;min-width:42px;height:42px;background:#29133e;color:#d96bff}.chatRow{border:1px solid #35213f;border-radius:19px;background:linear-gradient(145deg,#1c1225,#100b17);margin:7px 0;padding:11px;min-height:75px}.chatRow .avatar{position:relative}.chatRow .avatar:after{content:\'\';position:absolute;right:0;bottom:1px;width:10px;height:10px;border:2px solid #171020;border-radius:50%;background:#85818b}.chatRow .avatar.is-online:after{background:#27d980}.notification-item{border-radius:15px;margin:6px 0;background:#1b1125;border:1px solid #3b244a;padding:12px}.notification-item.unread{border-color:#9238c5;background:#241331}.zyra-reaction-picker{gap:4px!important;padding:5px 7px!important;justify-content:flex-start!important;flex-wrap:nowrap!important;overflow-x:auto}.zyra-reaction-choice{width:39px!important;height:39px!important;min-width:39px!important;padding:3px!important;border-radius:13px!important;font-size:22px!important}.zyra-post-actions{gap:0!important;padding:5px 2px!important}.zyra-post-actions button{min-width:0!important;flex:1;padding:5px 1px!important}.zyra-post-actions .zyra-picker-toggle{flex:0 0 38px!important}\nbody.zyra-light{--bg:#f3eef8;--panel:#fff;--panel2:#f7f2fb;--line:#dfd0e9;--txt:#21152b;--muted:#6f6179;background:#f3eef8;color:#21152b}body.zyra-light .app{background:linear-gradient(180deg,#f7f1fc,#eee7f5)}body.zyra-light .top{background:#fbf8fdf2;border-color:#e4d7eb;color:#24172e}body.zyra-light .brand small,body.zyra-light .muted,body.zyra-light .small{color:#71627b}body.zyra-light .post,body.zyra-light .card,body.zyra-light .settings-group,body.zyra-light .empty,body.zyra-light .tile{background:#fff;color:#24172e;border-color:#dfd1e8;box-shadow:0 3px 14px #39234a12}body.zyra-light .posttext,body.zyra-light .posthead b,body.zyra-light .setting-row,body.zyra-light .notification-copy{color:#24172e}body.zyra-light .composer{background:#fff;border-color:#dfd1e8}body.zyra-light .composer input,body.zyra-light .field,body.zyra-light .commentform input{background:#f8f4fb;color:#24172e;border-color:#d9c9e4}body.zyra-light .bottom{background:rgba(255,255,255,.96);border-color:#ded1e7;box-shadow:0 -5px 22px #35204418}body.zyra-light .navbtn{color:#62516d}body.zyra-light .navbtn.active{color:#8b20d8}body.zyra-light .chatThread{background:#f8f4fb;border-color:#dfd1e8}body.zyra-light .chatHead,body.zyra-light .sendMessage{background:#fff;border-color:#dfd1e8;color:#24172e}body.zyra-light .messageList{background:#f7f2fa}body.zyra-light .bubble{background:#e9e1ef;color:#24172e}body.zyra-light .bubble.mine{background:linear-gradient(125deg,#8a31e8,#d33cc4);color:#fff}body.zyra-light .chatRow{background:#fff;border-color:#e1d6e8;color:#24172e}body.zyra-light .notification-item{background:#fff;color:#24172e;border-color:#e1d6e8}body.zyra-light .notification-item.unread{background:#f4eaff;border-color:#c99ae8}\n.notification-avatar{overflow:hidden}.notification-avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}.message-emoji-picker{display:flex;flex-wrap:wrap;gap:5px;padding:9px 12px;background:#1b1026;border-top:1px solid #48245d}.message-emoji-picker button{width:38px;height:38px;border:0;border-radius:12px;background:#30203d;font-size:22px}.postimg{width:100%;height:auto;max-width:100%;max-height:70vh;min-height:0;object-fit:contain;object-position:center;background:#09060d}.profilecover{z-index:0}.public-profile-hero .profilehead{z-index:2}.public-profile-hero .profilehead h2{position:relative;z-index:3;text-shadow:0 1px 5px #0008}body.zyra-light .message-emoji-picker{background:#f8f3fb;border-color:#e7d9ef}body.zyra-light .message-emoji-picker button{background:#eee5f4}@media(max-width:390px){.message-emoji-picker{gap:3px;padding:7px}.message-emoji-picker button{width:34px;height:34px}}\n\n.loop-create-row{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 3px;color:#cbb3dd;font-size:12px}.loop-card{background:#120b1c;border:1px solid #5b287b;border-radius:20px;overflow:hidden;margin:10px 0 16px}.loop-card video{display:block;width:100%;max-height:72vh;min-height:220px;background:#050308;object-fit:contain}.loop-caption{padding:11px 13px;font-size:14px;white-space:pre-wrap}.loop-meta{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;color:#c5add8;font-size:11px}.loop-loading{display:flex;gap:9px;align-items:center;padding:12px;color:#d7b5ed}.loop-spinner{width:19px;height:19px;border:3px solid #6c3c83;border-top-color:#ed35c7;border-radius:50%;animation:zyraSpin .8s linear infinite}@keyframes zyraSpin{to{transform:rotate(360deg)}}.loop-upload-status{padding:12px;border:1px solid #57306e;border-radius:13px;margin:8px 0;color:#e6d4f1}\n.comment-sheet-back{position:fixed;inset:0;z-index:60;background:#000b;display:none;align-items:flex-end;justify-content:center}.comment-sheet-back.show{display:flex}.comment-sheet{width:min(100%,760px);height:min(82vh,760px);background:linear-gradient(155deg,#21102f,#100916 72%);border:1px solid #71318e;border-bottom:0;border-radius:25px 25px 0 0;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 -12px 40px #0009}.comment-sheet-handle{width:44px;height:4px;border-radius:8px;background:#9a83a8;margin:10px auto 8px}.comment-sheet-summary{display:flex;align-items:center;gap:9px;padding:12px 16px;border-bottom:1px solid #4a285b;font-size:14px}.comment-sheet-summary .reaction-bubbles{flex:1;display:flex;gap:3px}.comment-sheet-list{flex:1;overflow:auto;padding:9px 13px 18px;overscroll-behavior:contain}.zyra-comment{display:flex;gap:9px;padding:10px 2px;align-items:flex-start}.zyra-comment.reply{margin-left:35px;border-left:2px solid #71369a;padding-left:10px}.zyra-comment-avatar{width:38px;height:38px;flex:0 0 38px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#8122ff,#e638c6);font-weight:800;border:1px solid #bd6be8}.zyra-comment-bubble{background:#30213b;border-radius:5px 18px 18px 18px;padding:9px 12px;max-width:100%;overflow-wrap:anywhere}.zyra-comment-bubble b{display:block;font-size:13px;margin-bottom:3px;color:#f1dfff}.zyra-comment-bubble p{margin:0;font-size:14px;line-height:1.4}.zyra-comment-actions{display:flex;gap:16px;padding:5px 4px 0;color:#cdb8db;font-size:12px}.zyra-comment-actions button{background:none;border:0;padding:2px 0;color:inherit;font-weight:700}.zyra-comment-actions button.liked{color:#f05bd8}.comment-sheet-compose{padding:10px 12px calc(12px + env(safe-area-inset-bottom));border-top:1px solid #4a285b;background:#160d20}.comment-compose-tools{display:flex;align-items:center;gap:10px;margin-bottom:8px;color:#d8b9ed}.comment-compose-tools button{background:none;border:0;color:inherit;font-size:13px}.comment-compose-row{display:flex;align-items:center;gap:8px}.comment-compose-row input{min-width:0;flex:1;background:#2c2035;border:1px solid #624274;border-radius:24px;padding:12px 14px;color:#fff;outline:none}.comment-send{border:0;border-radius:50%;width:42px;height:42px;background:linear-gradient(135deg,#8520ff,#e735c8);font-size:19px}.create-choice-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0}.create-choice{background:linear-gradient(145deg,#2b1740,#1b1027);border:1px solid #754098;border-radius:18px;padding:20px 10px;text-align:center}.create-choice span{display:block;font-size:34px;margin-bottom:8px}.create-choice b{display:block}.create-choice small{color:#c6add7}.comment-sheet-title{font-weight:800;font-size:16px}.feed-tools{display:flex;gap:8px;margin:8px 0 14px}.feed-tools button,.post-owner-tools button{background:#291638;border:1px solid #62327d;color:#eadcf5;border-radius:12px;padding:9px 12px}.post-owner-tools{display:flex;gap:8px;flex-wrap:wrap;padding:0 12px 12px}.load-more{width:100%;padding:13px;border:1px solid #74379a;border-radius:14px;background:#28143a;color:#fff;margin:5px 0 18px}<style>.module-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}.module-head .title{margin-bottom:2px}.module-card{background:linear-gradient(145deg,#21122f,#120a1b);border:1px solid #51266a;border-radius:20px;padding:13px;margin:12px 0}.module-item{display:flex;gap:11px;align-items:center;padding:13px 4px;border-bottom:1px solid #382044}.module-thumb{width:66px;height:66px;flex:0 0 66px;object-fit:cover;border-radius:14px;background:linear-gradient(135deg,#7120b9,#e832bd)}.module-meta{flex:1;min-width:0}.module-meta b{display:block;overflow-wrap:anywhere}.module-meta small{display:block;color:#c5afd5;margin-top:3px}.module-actions{display:flex;gap:7px;flex-wrap:wrap;margin-top:8px}.module-actions button{background:#392348;border:1px solid #674080;border-radius:11px;padding:8px 11px}.module-actions .primary{background:linear-gradient(100deg,#801bff,#e52ac5);border:0}\n/* V5.16: identidade visual e menus contextuais */\n.tabs .tab{color:#f5eaff!important;background:transparent!important;border:0!important;border-bottom:3px solid transparent!important;border-radius:0!important;box-shadow:none!important}\n.tabs .tab.active{color:#df72ff!important;border-bottom-color:#ed35c7!important;text-shadow:0 0 12px #d02cff!important}\n.tabs .tab.active:after{content:none!important}\n.posthead{position:relative}\n.post-menu-trigger{margin-left:auto;flex:0 0 38px;width:38px;height:38px;border:1px solid #58316f;border-radius:50%;background:#281638;color:#f2dfff;font-size:22px;line-height:1}\n.post-menu{display:none;position:absolute;right:10px;top:54px;z-index:8;width:min(245px,75vw);padding:7px;background:#21132f;border:1px solid #8a3ab1;border-radius:16px;box-shadow:0 12px 32px #000b}\n.post-menu.open{display:block}\n.post-menu button{display:flex;width:100%;align-items:center;gap:10px;padding:12px 10px;border:0;border-radius:10px;background:transparent;color:#f6eaff;text-align:left;font-size:13px}\n.post-menu button:active,.post-menu button:hover{background:#48205f}\n.post-menu button.danger{color:#ff91ac}\n.admin-help{padding:13px;border:1px solid #70418b;border-radius:14px;background:#21132f;color:#ead9f6;line-height:1.5}\n.admin-stat{min-height:90px;display:flex;flex-direction:column;justify-content:space-between}\n.admin-stat strong{font-size:26px;color:#e7a0ff}\n\n/* V5.18 — acabamento do compositor, navegação e ações do feed */\n.create-choice-grid{grid-template-columns:repeat(2,minmax(0,1fr))}\n\n.zyra-post-actions{display:flex!important;visibility:visible!important;opacity:1!important;min-height:48px;gap:4px}\n.zyra-post-actions button{display:flex!important;align-items:center;justify-content:center;gap:5px;min-width:0;padding:8px 4px;font-size:12px}\n.zyra-post-actions button .zyra-action-icon{font-size:17px}\n.post-user-link{display:flex;align-items:center;gap:10px;flex:1;min-width:0;padding:0;border:0;background:transparent;color:inherit;text-align:left}\n.post-user-link .avatar{flex:0 0 45px}\n.post-menu-trigger{margin-left:auto;flex:0 0 38px;width:38px;height:38px;border:1px solid #58316f;border-radius:50%;background:#281638;color:#f2dfff;font-size:22px}\n.post-menu{display:none;position:absolute;right:10px;top:54px;z-index:15;width:min(245px,75vw);padding:7px;background:#21132f;border:1px solid #8a3ab1;border-radius:16px;box-shadow:0 12px 32px #000b}\n.post-menu.open{display:block}\n.post-menu button{display:flex;width:100%;align-items:center;gap:10px;padding:12px 10px;border:0;border-radius:10px;background:transparent;color:#f6eaff;text-align:left;font-size:13px}\n.post-menu button.danger{color:#ff91ac}\n.posthead{position:relative}\n.chat-notes-rail{min-height:115px}\n.note-person{cursor:pointer}\n.tab,.navbtn{touch-action:manipulation}\n</style>\n<style>\n/* V5.22 — ações inspiradas nos quatro ícones de referência */\n.zyra-reference-actions{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));align-items:stretch;gap:3px!important;padding:7px 5px!important;border-top:1px solid #432254;border-bottom:0}\n.zyra-reference-actions button{min-width:0!important;min-height:45px!important;display:flex!important;flex-direction:row;align-items:center;justify-content:center;gap:6px;padding:6px 3px!important;border:1px solid transparent!important;border-radius:12px!important;background:transparent!important;color:#e6d8f0!important;white-space:nowrap}\n.zyra-reference-actions button:active{background:#57236d!important}\n.zyra-reference-actions button.on{color:#f04bbd!important;background:#51204f!important}\n.zyra-reference-actions .zyra-action-icon{display:inline-flex;align-items:center;justify-content:center;margin:0;width:23px;height:23px;font-size:20px;flex:0 0 23px}\n.zyra-reference-actions .zyra-action-icon svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}\n.zyra-reference-actions .zyra-action-label{font-size:11px;line-height:1.1}\n.create-choice-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}\n.create-choice{min-height:155px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px}\n.create-choice span{font-size:36px}\n@media(max-width:380px){.zyra-reference-actions .zyra-action-label{font-size:10px}.zyra-reference-actions button{gap:3px;padding:5px 1px!important}}\n</style>\n</head>\n<body>\n<div class="auth-screen" id="authScreen">\n  <div class="auth-card">\n    <div class="auth-brand"><div class="auth-logo">Z</div><div><h1>ZYRA</h1><small>Criar, não só pensar.</small></div></div>\n    <h2 id="authTitle">Bem-vindo à ZYRA</h2>\n    <p class="auth-sub" id="authSubtitle">Entra na tua conta para continuar.</p>\n    <form id="authForm" onsubmit="submitAuth(event)">\n      <input class="auth-input" id="authName" autocomplete="name" placeholder="O teu nome" maxlength="60" style="display:none">\n      <input class="auth-input" id="authEmail" type="email" autocomplete="email" placeholder="E-mail" maxlength="254" required>\n      <input class="auth-input" id="authPassword" type="password" autocomplete="current-password" placeholder="Palavra-passe" minlength="8" maxlength="128" required>\n      <button class="auth-submit" id="authSubmit" type="submit">Entrar</button>\n    </form>\n    <button class="auth-forgot" id="zyraForgotPassword" type="button" style="display:none">Esqueceste-te da palavra-passe?</button>\n    <div class="auth-error" id="authError" role="status"></div>\n    <button class="auth-switch" id="authSwitch" type="button" onclick="toggleAuthMode()">Ainda não tens conta? Criar conta</button>\n    <p class="auth-foot">ZYRA · Connect to the World</p>\n  </div>\n</div>\n<div class="app" id="zyraApp">\n<header class="top"><div class="topline"><div class="brand"><div class="logo">Z</div><div><h1>ZYRA</h1><small>Criar, não só pensar.</small></div></div><div class="topactions"><button class="round" onclick="openCreate()">＋</button><button class="round" onclick="go(\'search\')">⌕</button><button class="round" onclick="go(\'menu\')">☰</button></div></div>\n<div class="tabs">\n<button class="tab active" aria-label="Início" data-screen="home" onclick="go(\'home\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="m3 10 9-7 9 7v10h-6v-7H9v7H3z"/></svg></button>\n<button class="tab" aria-label="Amigos" data-screen="friends" onclick="go(\'friends\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-4M16 3a4 4 0 0 1 0 8"/></svg><i class="notify" id="friendTabBadge" style="display:none"></i></button>\n<button class="tab" aria-label="Conversas" data-screen="messages" onclick="go(\'messages\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-9 8.5 9 9 0 0 1-4-.9L3 21l2-4.6A8.5 8.5 0 1 1 21 11.5Z"/></svg></button>\n<button class="tab" aria-label="Loops" data-screen="loops" onclick="go(\'loops\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="m10 8 6 4-6 4z"/></svg></button>\n<button class="tab" aria-label="Alertas" data-screen="alerts" onclick="go(\'alerts\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/></svg><i class="notify" id="alertTabBadge" style="display:none"></i></button>\n<button class="tab" aria-label="Estatísticas" data-screen="stats" data-screen="stats" onclick="go(\'stats\',this)"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4"/><path d="M7 16v-4h3v4M14 16V7h3v9"/></svg></button></div></header>\n<main>\n<section id="home" class="screen active">\n<div class="composer composer-expanded"><button type="button" class="avatar avatarTap" id="miniAvatar" aria-label="Abrir o meu perfil" onclick="go(\'profile\')">C</button><div class="composer-main"><input id="quickPostText" placeholder="O que queres partilhar hoje?" maxlength="5000" onkeydown="if(event.key===\'Enter\'&&!event.shiftKey){event.preventDefault();quickTextPost()}"><div class="composer-tools"><button class="composer-tool" onclick="openPhotoComposer()" aria-label="Adicionar fotografia"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7.5h3l1.5-2h7l1.5 2h3A1.5 1.5 0 0 1 21.5 9v9A1.5 1.5 0 0 1 20 19.5H4A1.5 1.5 0 0 1 2.5 18V9A1.5 1.5 0 0 1 4 7.5Z"/><circle cx="12" cy="13" r="3.5"/></svg> Foto</button><button class="composer-tool" onclick="openLoopFromCreate()">▶ Loop</button><button class="composer-publish" onclick="quickTextPost()">Publicar</button></div></div></div>\n<div class="stories" id="stories"><div class="story" onclick="openStoryCreate()"><span class="count">＋</span><strong>Adicionar história</strong></div><div class="story" onclick="viewStory(\'Caiper Tugano\')"><span class="count">3</span><strong>Caiper Tugano</strong></div><div class="story" onclick="viewStory(\'Oportunidades\')"><span class="count">3</span><strong>Oportunidades</strong></div><div class="story" onclick="viewStory(\'Yuna\')"><span class="count">1</span><strong>Yuna</strong></div></div>\n<div id="feed"></div>\n</section>\n<section id="menu" class="screen"><h2 class="title">ZYRA</h2><div class="card" onclick="go(\'profile\')"><div style="display:flex;align-items:center;gap:13px"><div class="avatar" id="menuAvatar">C</div><div><b id="menuName" style="font-size:19px">Cris</b><div class="small">Ver meu perfil</div></div><span style="margin-left:auto;font-size:26px">›</span></div></div><div class="grid">\n<button class="tile" onclick="go(\'friends\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-4M16 3a4 4 0 0 1 0 8"/></svg></span><b>Amigos</b></button><button class="tile" onclick="go(\'messages\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-9 8.5 9 9 0 0 1-4-.9L3 21l2-4.6A8.5 8.5 0 1 1 21 11.5Z"/></svg></span><b>Conversas</b></button><button class="tile" onclick="go(\'loops\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="m10 8 6 4-6 4z"/></svg></span><b>ZYRA Loops</b></button><button class="tile" onclick="go(\'groups\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-4M16 3a4 4 0 0 1 0 8"/></svg></span><b>Grupos</b></button><button class="tile" onclick="go(\'market\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10h18l-1.5-6h-15zM5 10v10h14V10M9 20v-6h6v6"/></svg></span><b>ZYRA Market</b></button><button class="tile" onclick="go(\'saved\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v19l-6-4-6 4z"/></svg></span><b>Salvos</b></button><button class="tile" onclick="go(\'events\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 2v6M17 2v6M3 10h18"/></svg></span><b>Eventos</b></button><button class="tile" onclick="go(\'live\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="11" r="2"/><path d="M12 18v4M8 22h8M5 7a10 10 0 0 0 0 8M19 7a10 10 0 0 1 0 8M2 4a14 14 0 0 0 0 14M22 4a14 14 0 0 1 0 14"/></svg></span><b>Diretos</b></button><button class="tile" onclick="go(\'ai\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="3"/><path d="M8 7V4h8v3M8 13h.01M16 13h.01M9 17h6"/></svg></span><b>ZYRA AI</b></button><button class="tile" onclick="go(\'alerts\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/></svg></span><b>Alertas <span class="badge" id="alertBadge" style="display:none">0</span></b></button><button class="tile" onclick="go(\'settings\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19 15l2 1-2 4-2-1-2 1v2h-5v-2l-2-1-2 1-2-4 2-1v-2l-2-1 2-4 2 1 2-1V6h5v2l2 1 2-1 2 4-2 1z"/></svg></span><b>Configurações</b></button><button class="tile" onclick="go(\'help\')"><span class="ico"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9.6 9a2.5 2.5 0 1 1 4.3 1.7c-1.2 1.1-1.9 1.4-1.9 3M12 17h.01"/></svg></span><b>Ajuda</b></button></div><div class="session-card" style="margin-top:20px"><div class="session-card-head"><span class="session-card-icon">⇥</span><div><b style="font-size:19px">Sessão</b><div class="small">Acesso à tua conta</div></div></div><p>A tua conta ZYRA está ligada neste dispositivo. Podes terminar a sessão quando quiseres.</p><button class="session-end" onclick="logoutZYRA()">Terminar sessão</button></div><p style="text-align:center;color:#c34cff;margin:25px">ZYRA · Connect to the World</p></section>\n<section id="profile" class="screen"><div class="profilecover" id="profileCover"></div><div class="profilehead"><button type="button" class="avatar avatarTap" id="profileAvatar" aria-label="Editar fotografia do perfil" onclick="editProfile()">C</button><div><h2 id="profileName">Cris</h2><span class="small"><button type="button" class="friend-count-link" onclick="openProfileFriends()"><b id="profileFriendCount">0</b> amigos</button> · <b id="profilePostCount">0</b> publicações · <b id="profileEngagementCount">0</b> reações · <b id="profileLoopCount">0</b> Loops</span></div></div><div class="card"><div id="bioText">Criar, não só pensar.</div><div class="small" id="profileCitySummary">📍 Localização não indicada</div><div class="profile-info-grid"><div class="profile-info-chip"><b>IDENTIFICAÇÃO</b><span id="profileAccountLabel">Membro ZYRA</span></div><div class="profile-info-chip"><b>PRIVACIDADE</b><span id="profileInfoVisibilitySummary">Público</span></div></div><div class="actions"><button class="primary" onclick="editProfile()">Editar perfil</button><button onclick="shareProfile()">↗ Partilhar perfil</button></div></div><div class="profiletabs"><button class="active" data-profile-filter="all" onclick="profileFilter(\'all\',this)">Tudo</button><button data-profile-filter="photo" onclick="profileFilter(\'photo\',this)">Fotos</button><button data-profile-filter="loop" onclick="profileFilter(\'loop\',this)">▶ Loops</button></div><div class="loop-create-row"><span>Vídeos curtos da tua comunidade</span><button class="primary" onclick="openLoopPicker()">＋ Criar Loop</button><input id="loopFileInput" type="file" accept="video/mp4,video/webm,video/quicktime" hidden onchange="uploadLoop(this)"></div><div id="profilePosts" class="empty">As tuas publicações aparecerão aqui.</div><div class="card profile-settings-card"><div style="display:flex;align-items:center;justify-content:space-between;gap:10px"><b>Definições do perfil</b><button class="miniAction" onclick="editProfile()">Editar</button></div><div class="rowline"><span class="ico">✎</span><span><b>Informações pessoais</b><small class="small" style="display:block">Atualiza o teu nome, biografia, cidade e fotografias</small></span></div><div class="rowline"><span class="ico">◉</span><span style="flex:1"><b>Visibilidade das publicações</b><small class="small" style="display:block">Escolhe quem pode ver as tuas publicações</small></span><span class="small" id="profileAudienceLabel">Público</span></div><div class="rowline"><span class="ico">🔔</span><span style="flex:1"><b>Pedidos de amizade</b><small class="small" style="display:block">Permitir que outras pessoas te enviem pedidos</small></span><span class="small" id="profileFriendRequestsLabel">Ativos</span></div><button class="setting-row" style="width:100%" onclick="go(\'settings\')"><span class="setting-icon">⚙</span><span><b>Mais definições e privacidade</b><small>Controla a tua conta e experiência</small></span><span class="chev">›</span></button></div><div class="card"><b>Informações pessoais</b><div class="rowline"><span class="ico">⌖</span><span id="profileCity">Luanda</span></div><div class="rowline"><span class="ico">✉</span><span id="profileEmail">E-mail da conta</span></div><div class="rowline"><span class="ico">▤</span><span>ID da conta: <b id="profileAccountId">—</b></span></div><div class="rowline"><span class="ico">◉</span><span>Visibilidade: <b id="profileVisibility">Público</b></span></div></div></section>\n<section id="publicProfile" class="screen"><button class="miniAction" onclick="go(\'friends\')">← Voltar</button><div class="public-profile-hero"><div class="profilecover" id="publicCover"></div><div class="profilehead"><div class="avatar" id="publicAvatar">Z</div><div><h2 id="publicName">Perfil</h2><span class="small">Membro da comunidade ZYRA</span></div></div></div><div class="card"><div class="public-profile-bio" id="publicBio">Ainda não adicionou uma biografia.</div><div class="small" style="margin:8px 0">📍 <span id="publicCity">Localização não indicada</span></div><div id="publicPresence" class="presence-label"></div><div class="public-profile-stats"><span><button type="button" class="friend-count-link" onclick="openProfileFriends(window.zyraViewedProfileId)"><b id="publicFriends">0</b> amigos</button></span><span id="publicMemberLabel">Perfil ZYRA</span></div><div class="public-profile-actions" id="publicActions"></div></div><h3 class="title">Publicações</h3><div id="publicPosts" class="empty">A carregar publicações...</div></section><section id="search" class="screen"><h2 class="title">Pesquisar</h2><input class="field" id="searchInput" placeholder="Pessoas, publicações, grupos..." oninput="searchAll()"><div id="searchResults" class="empty">Pesquisa pessoas e publicações da comunidade ZYRA.</div></section>\n<section id="friends" class="screen"><h2 class="title">Amigos</h2><div class="card"><b>Descobrir pessoas</b><p class="small">Pesquisa contas da comunidade e envia pedidos de amizade.</p><input class="field" id="peopleSearch" placeholder="Pesquisar pessoas pelo nome" oninput="searchPeople()"><div id="peopleResults" class="empty">Escreve para encontrar pessoas na ZYRA.</div></div><div class="card"><b>Pedidos recebidos</b><div id="friendRequests" class="empty">A carregar pedidos...</div></div><div class="card"><b>Os meus amigos</b><div id="friendList" class="empty">A carregar amigos...</div></div><div class="card"><b>Comunidades ZYRA</b><p class="small">Os teus grupos têm uma área própria para publicações, fotografias e conversas.</p><button class="primary" onclick="go(&quot;groups&quot;)">Abrir Grupos ZYRA</button></div></section>\n<section id="messages" class="screen"><div class="chat-topline"><h2 class="title">Conversas <span style="color:#d44cff">Zyra</span></h2><div class="chat-top-actions"><button onclick="loadChats()" aria-label="Atualizar conversas">⟳</button><button onclick="go(\'search\')" aria-label="Pesquisar pessoas">⌕</button></div></div><div class="chat-notes-heading"><b>Notas e amigos</b><small>Partilha uma nota rápida</small></div><div id="chatNotesRail" class="chat-notes-rail"><div class="note-rail-loading">A carregar amigos...</div></div><div id="chatList"><div class="empty">Ainda não tens conversas. Abre o perfil de um amigo e toca em SMS para começar.</div></div><div id="chatThread" class="chatThread" style="display:none"><div class="chatHead"><button class="miniAction" onclick="closeChat()" aria-label="Voltar">‹</button><div class="chat-person"><span id="chatAvatar" class="avatar">Z</span><span class="chat-person-meta"><b id="chatTitle">Conversa</b><small id="chatPresence" class="presence-label">A verificar...</small></span></div><button class="miniAction" onclick="viewUserProfile(activeChatId)" aria-label="Abrir perfil">⋮</button></div><div id="messageList" class="messageList"></div><div id="messageEmojiPicker" class="message-emoji-picker" style="display:none"><button type="button" onclick="insertMessageEmoji(\'😊\')">😊</button><button type="button" onclick="insertMessageEmoji(\'😂\')">😂</button><button type="button" onclick="insertMessageEmoji(\'❤️\')">❤️</button><button type="button" onclick="insertMessageEmoji(\'😍\')">😍</button><button type="button" onclick="insertMessageEmoji(\'🥰\')">🥰</button><button type="button" onclick="insertMessageEmoji(\'🔥\')">🔥</button><button type="button" onclick="insertMessageEmoji(\'👍\')">👍</button><button type="button" onclick="insertMessageEmoji(\'🙏\')">🙏</button><button type="button" onclick="insertMessageEmoji(\'😢\')">😢</button><button type="button" onclick="insertMessageEmoji(\'😮\')">😮</button><button type="button" onclick="insertMessageEmoji(\'🎉\')">🎉</button><button type="button" onclick="insertMessageEmoji(\'💜\')">💜</button></div><div class="sendMessage"><input id="messageImage" type="file" accept="image/*" hidden onchange="previewMessageImage()"><button class="miniAction attachMessage" type="button" onclick="$(\'messageImage\').click()" title="Anexar fotografia">＋</button><input id="messageInput" class="field" maxlength="2000" placeholder="Mensagem..." onkeydown="if(event.key===\'Enter\'){event.preventDefault();sendDirectMessage()}"><button class="miniAction" type="button" onclick="toggleMessageEmojiPicker()" aria-label="Abrir emojis">☺</button><button class="primary" type="button" onclick="sendDirectMessage(event)" aria-label="Enviar mensagem">➤</button></div><div id="messageImagePreview" class="small" style="padding:0 12px 9px"></div></div></section>\n<section id="loops" class="screen"><h2 class="title">ZYRA Loops</h2><div class="empty">Vídeos curtos da comunidade aparecerão aqui.</div><div class="card"><b>Publicar um Loop</b><p class="small">A publicação de vídeo ainda precisa de armazenamento e servidor.</p><button class="primary" onclick="toast(\'Upload de vídeos ainda não configurado.\')">＋ Criar Loop</button></div></section>\n<section id="alerts" class="screen"><div class="alerts-heading"><div><h2 class="title">Notificações</h2><p class="small">Novidades e atividade da tua conta</p></div><button class="miniAction" onclick="markAllNotificationsRead()">Marcar tudo como lido</button></div><div id="notificationList" class="notification-list"><div class="empty">A carregar notificações...</div></div></section>\n<section id="groups" class="screen"><div class="module-head"><div><h2 class="title">👥 Grupos</h2><p class="small">Comunidades para conversar e partilhar.</p></div><button class="primary" onclick="createZYRAGroup()">＋ Criar</button></div><div class="module-card"><input class="field" id="groupFilter" placeholder="Pesquisar comunidades" oninput="filterModuleCards(\'zyraGroupsList\',this.value)"><div id="zyraGroupsList" class="empty">A carregar comunidades...</div></div><div id="zyraGroupDetail" class="module-card" style="display:none"></div></section>\n<section id="market" class="screen"><div class="module-head"><div><h2 class="title">🛍️ ZYRA Market</h2><p class="small">Compra e vende dentro da comunidade.</p></div><button class="primary" onclick="openMarketCreate()">＋ Anunciar</button></div><input class="field" id="marketFilter" placeholder="Pesquisar produtos" oninput="filterModuleCards(\'marketListings\',this.value)"><div id="marketListings" class="empty">A carregar anúncios...</div></section>\n<section id="saved" class="screen"><h2 class="title">Salvos</h2><div id="savedPosts" class="empty">As publicações que guardares aparecerão aqui.</div></section>\n<section id="events" class="screen"><div class="module-head"><div><h2 class="title">📅 Eventos</h2><p class="small">Encontros e atividades da comunidade.</p></div><button class="primary" onclick="openEventCreate()">＋ Criar</button></div><div id="zyraEventsList" class="empty">A carregar eventos...</div></section>\n<section id="live" class="screen"><h2 class="title">Diretos</h2><div class="empty">Os diretos da comunidade aparecerão aqui.</div><button class="primary" onclick="toast(\'Transmissões ao vivo precisam de integração de vídeo.\')">Iniciar direto</button></section>\n<section id="ai" class="screen"><h2 class="title">ZYRA AI</h2><div class="card"><b>Assistente criativo</b><p class="small">Esta área está preparada visualmente. Para responder com IA será necessária uma ligação segura a um serviço de IA.</p><input class="field" placeholder="Escreve uma ideia..."><button class="primary" onclick="toast(\'A IA ainda não está ligada a um serviço.\')">Enviar</button></div></section>\n<section id="settings" class="screen">\n<h2 class="title">Configurações e privacidade</h2>\n<div class="card" id="zyraAdminEntry" style="display:none"><b>ZYRA · Painel profissional</b><p class="small">Indicadores da plataforma, denúncias e moderação.</p><button class="primary" onclick="openZYRAAdmin()">Abrir painel de administração</button><div id="zyraAdminPanel"></div></div><div class="card settings-intro"><b>Centro de configurações ZYRA</b><p class="small">Gere o teu acesso, segurança, privacidade e preferências da ZYRA.</p></div>\n<div class="settings-group">\n<h3>Conta e segurança</h3>\n<div class="account-tools-grid">\n<button class="account-tool" onclick="switchAccountMode(\'register\')"><span class="tool-icon">♙+</span><b>Criar conta</b><small>Registar uma nova conta ZYRA</small></button>\n<button class="account-tool" onclick="switchAccountMode(\'login\')"><span class="tool-icon">⇥</span><b>Iniciar sessão</b><small>Entrar noutra conta existente</small></button>\n<button class="account-tool" onclick="showAccountProtection()"><span class="tool-icon">♢</span><b>Proteção</b><small>Como protegemos a tua conta</small></button>\n<button class="account-tool" onclick="showIndividualAccount()"><span class="tool-icon">▤</span><b>Contas individuais</b><small>Os teus dados ficam separados</small></button>\n</div>\n</div>\n<div class="settings-group">\n<h3>Conta</h3>\n<button class="setting-row" onclick="editProfile()"><span class="setting-icon">♙</span><span><b>Informações do perfil</b><small>Nome, biografia, cidade e fotografias</small></span><span class="chev">›</span></button>\n<button class="setting-row" onclick="showSettingInfo(\'Conta e acesso\',\'A gestão real de palavra-passe, e-mail de recuperação e sessões exige autenticação e um servidor seguro. Esta demonstração não recolhe palavras-passe.\')"><span class="setting-icon">⚙</span><span><b>Conta e acesso</b><small>Dados de acesso e segurança</small></span><span class="chev">›</span></button>\n<button class="setting-row" onclick="exportData()"><span class="setting-icon">⇩</span><span><b>Descarregar os meus dados</b><small>Exportar os dados guardados neste dispositivo</small></span><span class="chev">›</span></button>\n</div>\n<div class="settings-group">\n<h3>Preferências</h3>\n<label class="setting-row"><span class="setting-icon">🌙</span><span><b>Modo escuro</b><small>Manter o visual escuro da ZYRA</small></span><input class="toggle" id="prefDark" type="checkbox" checked onchange="savePreference(\'dark\',this.checked)"></label>\n<label class="setting-row"><span class="setting-icon">🔔</span><span><b>Notificações</b><small>Ativar avisos nesta demonstração</small></span><input class="toggle" id="prefNotifications" type="checkbox" checked onchange="savePreference(\'notifications\',this.checked)"></label>\n<div class="settings-group" style="margin:8px 0 12px;padding:10px;border:1px solid #47235e;border-radius:14px"><h3>Notificações dentro da ZYRA</h3>\n<label class="setting-row"><span>❤️ Reações</span><input class="toggle" id="prefNotifyReactions" type="checkbox" checked onchange="savePreference(\'notifyReactions\',this.checked)"></label>\n<label class="setting-row"><span>💬 Comentários</span><input class="toggle" id="prefNotifyComments" type="checkbox" checked onchange="savePreference(\'notifyComments\',this.checked)"></label>\n<label class="setting-row"><span>↩️ Respostas</span><input class="toggle" id="prefNotifyReplies" type="checkbox" checked onchange="savePreference(\'notifyReplies\',this.checked)"></label>\n<label class="setting-row"><span>✉️ Mensagens</span><input class="toggle" id="prefNotifyMessages" type="checkbox" checked onchange="savePreference(\'notifyMessages\',this.checked)"></label>\n<label class="setting-row"><span>👥 Pedidos de amizade</span><input class="toggle" id="prefNotifyFriendRequests" type="checkbox" checked onchange="savePreference(\'notifyFriendRequests\',this.checked)"></label>\n<label class="setting-row"><span>🤝 Amizades aceites</span><input class="toggle" id="prefNotifyFriendAccepted" type="checkbox" checked onchange="savePreference(\'notifyFriendAccepted\',this.checked)"></label></div>\n<label class="setting-row"><span class="setting-icon">▶</span><span><b>Reprodução automática de vídeos</b><small>Preferência para vídeos e Loops</small></span><input class="toggle" id="prefAutoplay" type="checkbox" onchange="savePreference(\'autoplay\',this.checked)"></label>\n<label class="setting-row"><span class="setting-icon">▤</span><span><b>Poupar dados</b><small>Preferir carregamento de mídia mais leve</small></span><input class="toggle" id="prefDataSaver" type="checkbox" onchange="savePreference(\'dataSaver\',this.checked)"></label>\n<div class="setting-row"><span class="setting-icon">🌐</span><span><b>Idioma</b><small>Idioma da interface</small></span><select class="setting-select" id="prefLanguage" onchange="savePreference(\'language\',this.value)"><option value="pt">Português</option><option value="en">English</option></select></div>\n</div>\n<div class="settings-group">\n<h3>Privacidade</h3>\n<div class="setting-row"><span class="setting-icon">◉</span><span><b>Quem pode ver as minhas publicações</b><small>Define o público predefinido</small></span><select class="setting-select" id="prefAudience" onchange="savePreference(\'audience\',this.value)"><option value="public">Público</option><option value="friends">Amigos</option><option value="private">Só eu</option></select></div>\n<div class="setting-row"><span class="setting-icon">♙</span><span><b>Visibilidade das informações do perfil</b><small>Controla quem vê a biografia e a localização</small></span><select class="setting-select" id="prefProfileInfoAudience" onchange="savePreference(\'profileInfoAudience\',this.value)"><option value="public">Público</option><option value="friends">Amigos</option><option value="private">Só eu</option></select></div>\n<label class="setting-row"><span class="setting-icon">☑</span><span><b>Permitir pedidos de amizade</b><small>Controla os pedidos de ligação</small></span><input class="toggle" id="prefFriendRequests" type="checkbox" checked onchange="savePreference(\'friendRequests\',this.checked)"></label>\n<button class="setting-row" onclick="showSettingInfo(\'Bloqueios\',\'A lista de utilizadores bloqueados será sincronizada quando a ZYRA tiver contas e servidor online.\')"><span class="setting-icon">⊘</span><span><b>Utilizadores bloqueados</b><small>Gerir quem não pode contactar-te</small></span><span class="chev">›</span></button>\n</div>\n<div class="settings-group">\n<h3>Ajuda e informações</h3>\n<button class="setting-row" onclick="go(\'help\')"><span class="setting-icon">?</span><span><b>Centro de ajuda</b><small>Ajuda para utilizar a ZYRA</small></span><span class="chev">›</span></button>\n<button class="setting-row" onclick="showSettingInfo(\'Sobre a ZYRA\',\'ZYRA — Criar, não só pensar.\\nConnect to the World.\\nVersão de demonstração local.\')"><span class="setting-icon">ⓘ</span><span><b>Sobre a ZYRA</b><small>Identidade e versão da aplicação</small></span><span class="chev">›</span></button>\n<button class="setting-row danger-row" onclick="clearLocalData()"><span class="setting-icon">⌫</span><span><b>Limpar dados deste dispositivo</b><small>Apagar publicações, histórias e preferências locais</small></span><span class="chev">›</span></button>\n</div>\n<div class="settings-group logout-group"><h3>Sessão</h3><button class="setting-row danger-row" onclick="logoutZYRA()"><span class="setting-icon">⇥</span><span><b>Terminar sessão</b><small>Sair da tua conta ZYRA neste dispositivo</small></span><span class="chev">›</span></button></div><p class="settings-foot">ZYRA · Connect to the World</p>\n</section>\n<section id="help" class="screen"><h2 class="title">Ajuda</h2><div class="empty">Centro de ajuda ZYRA<br><br>Esta é uma versão de demonstração local. Para ajuda sobre o protótipo, consulta as instruções do projeto.</div></section>\n<section id="stats" class="screen"><h2 class="title">Painel de estatísticas</h2><div class="card"><p class="small">Indicadores reais da plataforma e ferramentas de moderação. O acesso é reservado à conta administradora.</p><div id="zyraStatsPanel"><div class="empty">A carregar estatísticas…</div></div><button class="primary" onclick="openZYRAAdmin()">Atualizar painel</button></div></section>\n</main>\n<div class="modalback" id="confirmModal" role="dialog" aria-modal="true" aria-labelledby="confirmTitle"><div class="modal confirm-modal"><h2 id="confirmTitle">Confirmar ação</h2><p id="confirmMessage" class="small" style="font-size:14px;line-height:1.5"></p><div class="modalactions"><button id="confirmCancel" onclick="resolveZYRAConfirm(false)">Cancelar</button><button class="primary" id="confirmAccept" onclick="resolveZYRAConfirm(true)">Continuar</button></div></div></div><nav class="bottom" aria-label="Navegação principal">\n<button class="zyraMini active" aria-label="Início ZYRA" title="Início" data-screen="home" onclick="go(\'home\',this)">Z</button>\n<button class="navbtn" data-screen="search" onclick="go(\'search\',this)" aria-label="Pesquisar"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.8" cy="10.8" r="7.2"/><path d="m16 16 5 5"/></svg><small>Pesquisar</small></button>\n<button class="navbtn createNav" aria-label="Criar" onclick="openCreate()"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></button>\n<button class="navbtn" data-screen="messages" onclick="go(\'messages\',this)" aria-label="Conversas"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-9 8.5 9 9 0 0 1-4-.9L3 21l2-4.6A8.5 8.5 0 1 1 21 11.5Z"/></svg><i class="dot"></i><small>Conversas</small></button>\n<button class="navbtn" data-screen="profile" onclick="go(\'profile\',this)" aria-label="Perfil"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c.5-4.2 3.4-6.5 8-6.5s7.5 2.3 8 6.5"/></svg><small>Perfil</small></button>\n</nav></div>\n<div class="modalback" id="createModal" onclick="if(event.target===this)closeModal(\'createModal\')"><div class="modal"><h2>Criar publicação</h2><textarea id="postText" class="field" placeholder="O que queres criar hoje?"></textarea><label class="small">Imagem (opcional)</label><input id="postFile" type="file" accept="image/*" class="field"><div class="modalactions"><button onclick="closeModal(\'createModal\')">Cancelar</button><button class="primary" onclick="publish()">Publicar</button></div></div></div>\n<div class="modalback" id="storyModal" onclick="if(event.target===this)closeModal(\'storyModal\')"><div class="modal"><h2>Adicionar história</h2><input id="storyText" class="field" placeholder="Escreve uma história curta"><input id="storyFile" type="file" accept="image/*" class="field"><div class="modalactions"><button onclick="closeModal(\'storyModal\')">Cancelar</button><button class="primary" onclick="addStory()">Partilhar história</button></div></div></div>\n<div class="modalback" id="viewModal" onclick="if(event.target===this)closeModal(\'viewModal\')"><div class="modal"><div class="storyviewer" id="storyViewer">História</div><div class="modalactions"><button class="primary" onclick="closeModal(\'viewModal\')">Fechar</button></div></div></div>\n<div class="modalback" id="editModal" onclick="if(event.target===this)closeModal(\'editModal\')"><div class="modal"><h2>Editar perfil</h2><input id="editName" class="field" placeholder="Nome"><input id="editBio" class="field" placeholder="Biografia"><input id="editCity" class="field" placeholder="Cidade"><label class="small">Foto de perfil</label><input id="editAvatar" type="file" accept="image/*" class="field"><label class="small">Imagem de capa</label><input id="editCover" type="file" accept="image/*" class="field"><div class="modalactions"><button onclick="cancelProfileEdit()">Cancelar</button><button class="primary" onclick="saveProfile()">Guardar</button></div></div></div>\n<div id="dbStatus" class="db-status">ZYRA · Base local</div><div id="toast" style="position:fixed;z-index:50;bottom:100px;left:50%;transform:translateX(-50%);background:#3b2050;border:1px solid #a34bd2;border-radius:22px;padding:10px 16px;display:none;max-width:90%;text-align:center"></div>\n<script>\nconst $=id=>document.getElementById(id); let storeKey=\'zyra_local_v2\'; let currentUser=null; let authMode=\'login\';\nlet data={name:\'Cris\',bio:\'Criar, não só pensar.\',city:\'Luanda\',avatar:\'\',cover:\'\',posts:[],saved:[],stories:[]};\ntry{const old=JSON.parse(localStorage.getItem(storeKey)||\'null\');if(old)data={...data,...old}}catch(e){}\nconst defaults=[{id:\'demo1\',name:\'NguimbeFute\',time:\'2 h\',text:\'JONATHAN BUATU ULTRAPASSA VATA E TORNA-SE O 12.º ANGOLANO COM MAIS INTERNACIONALIZAÇÕES...\',image:\'\',likes:12,comments:[]},{id:\'demo2\',name:\'Angola Criativa\',time:\'5 h\',text:\'Partilha as tuas ideias, fotografias e momentos com a comunidade ZYRA.\',image:\'\',likes:7,comments:[]}];\nlet liked=new Set(), filter=\'all\';\nasync function socialRequest(path,method=\'GET\',payload=null){\n  const options={method,credentials:\'same-origin\',headers:{}};\n  if(payload!==null){options.headers[\'Content-Type\']=\'application/json\';options.body=JSON.stringify(payload)}\n  const response=await fetch(path,options);let result={};try{result=await response.json()}catch(e){}\n  if(!response.ok)throw new Error(result.error||\'Não foi possível concluir a operação.\');\n  return result;\n}\nconst SOCIAL_REACTIONS=[[\'❤️\',\'Amei\'],[\'😂\',\'Divertido\'],[\'😮\',\'Surpreso\'],[\'😢\',\'Triste\'],[\'😡\',\'Zangado\'],[\'🔥\',\'Incrível\']];\nfunction socialPostCard(p){window.zyraLastPosts=window.zyraLastPosts||[];window.zyraLastPosts=window.zyraLastPosts.filter(x=>Number(x.id)!==Number(p.id));window.zyraLastPosts.push(p);\n  const comments=(p.comments||[]).map(c=>`<div class="commentline" style="${c.parent_comment_id?\'margin-left:18px;border-left:2px solid #7436a0;padding-left:9px\':\'\'}"><b>${esc(c.name)}:</b> ${esc(c.text)} <button class="miniAction" onclick="showReplyBox(${p.id},${c.id})">Responder</button><div id="reply-box-${c.id}" style="display:none"><input class="field" id="reply-input-${c.id}" placeholder="Escreve a tua resposta"><button class="miniAction" onclick="socialReply(${p.id},${c.id})">Enviar resposta</button></div></div>`).join(\'\');\n  const image=p.image?`<img class="postimg" src="${p.image}" alt="Imagem da publicação">`:`<div class="postplaceholder">ZYRA · CONNECT TO THE WORLD</div>`;\n  const counts=p.reaction_counts||{};\n  const totalReactions=Object.values(counts).reduce((sum,n)=>sum+(Number(n)||0),0);\n  const reactionSummary=SOCIAL_REACTIONS.filter(([emoji])=>(counts[emoji]||0)>0).slice(0,3).map(([emoji])=>`<span>${emoji}</span>`).join(\'\');\n  const selected=SOCIAL_REACTIONS.find(([emoji])=>emoji===p.my_reaction);\n  const likeIcon=selected?selected[0]:\'♡\';\n  const picker=SOCIAL_REACTIONS.map(([emoji,label])=>`<button class="zyra-reaction-choice" title="${label}" aria-label="${label}" onclick="setSocialReaction(${p.id},\'${emoji}\')">${emoji}</button>`).join(\'\');\n  const commentCount=(p.comments||[]).length;\n  return `<article class="post"><div class="posthead"><button class="post-user-link" onclick="viewUserProfile(${p.owner_id})" aria-label="Abrir perfil de ${esc(p.name)}"><div class="avatar">${p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase())}</div><div class="meta"><b>${esc(p.name)}</b><div class="muted">${esc(p.time)} · 🌐 Público</div></div></button><button class="post-menu-trigger" aria-label="Mais opções da publicação" title="Mais opções" onclick="togglePostMenu(event,${p.id})">⋮</button><div class="post-menu" id="post-menu-${p.id}"><button onclick="saveSocialPost(${p.id},this)">☆ Guardar publicação</button><button onclick="copySocialPostLink(${p.id})">🔗 Copiar ligação</button>${currentUser&&Number(currentUser.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${p.id})">✎ Editar publicação</button><button class="danger" onclick="deleteSocialPost(${p.id})">⌫ Apagar publicação</button>`:`<button onclick="reportSocialPost(${p.id})">⚑ Denunciar publicação</button><button class="danger" onclick="blockSocialPostAuthor(${p.owner_id})">⊘ Bloquear utilizador</button>`}</div></div><p class="posttext">${esc(p.text||\'\')}</p>${image}<div class="zyra-engagement"><div class="zyra-reaction-summary">${reactionSummary}<span class="zyra-engagement-count">${totalReactions||\'\'}</span></div><span>${commentCount?commentCount+\' comentário\'+(commentCount===1?\'\':\'s\'):\'\'}</span></div><div class="zyra-reaction-picker" id="reaction-picker-${p.id}" style="display:none">${picker}</div><div class="postactions zyra-post-actions zyra-reference-actions">\n<button class="${selected?\'on\':\'\'}" title="${selected?selected[1]:\'Gostar\'}" aria-label="Gostar; mantém premido para ver as reações" onpointerdown="startZYRAReactionHold(${p.id})" onpointerup="cancelZYRAReactionHold()" onpointerleave="cancelZYRAReactionHold()" onpointercancel="cancelZYRAReactionHold()" onclick="handleZYRAHeartClick(event,${p.id})"><span class="zyra-action-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 8.8c0 5.1-8.8 11-8.8 11s-8.8-5.9-8.8-11A4.8 4.8 0 0 1 12 6.1a4.8 4.8 0 0 1 8.8 2.7Z"/></svg></span><span class="zyra-action-label">Gostar</span></button>\n<button title="Comentar" aria-label="Comentar" onclick="toggleComments(\'comments-social-${p.id}\')"><span class="zyra-action-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 11.5a8.5 8.5 0 0 1-8.5 8.5 9 9 0 0 1-4-.9L3 21l1.9-4.7A8.5 8.5 0 1 1 20.5 11.5Z"/></svg></span><span class="zyra-action-label">Comentar</span></button>\n<button title="Partilhar" aria-label="Partilhar" onclick="sharePost(${p.id})"><span class="zyra-action-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 2 9.5 14.5"/><path d="m22 2-7.5 20-5-7.5L2 9.5 22 2Z"/></svg></span><span class="zyra-action-label">Partilhar</span></button>\n<button title="Guardar publicação" aria-label="Guardar publicação" onclick="toggleSocialSaved(${p.id},this)"><span class="zyra-action-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3.5h12v17L12 16l-6 4.5v-17Z"/></svg></span><span class="zyra-action-label">Guardar</span></button>\n</div><div class="comments" id="comments-social-${p.id}" style="display:none">${comments}<div class="commentform"><input id="socialComment-${p.id}" placeholder="Escreve um comentário..."><button onclick="socialComment(${p.id})">Enviar</button></div></div></article>`;\n}\nasync function refreshNotificationBadges(){try{const r=await socialRequest(\'/api/social/notifications\');const n=r.unread||0;const alertBadge=$(\'alertBadge\'),tabBadge=$(\'alertTabBadge\');if(alertBadge){alertBadge.textContent=n>99?\'99+\':String(n);alertBadge.style.display=n?\'inline-block\':\'none\'}if(tabBadge){tabBadge.textContent=n>99?\'99+\':String(n);tabBadge.classList.toggle(\'wide\',n>9);tabBadge.style.display=n?\'grid\':\'none\'}const fr=await socialRequest(\'/api/social/friends\');const fb=$(\'friendTabBadge\');if(fb){const c=fr.requests.length;fb.textContent=c>99?\'99+\':String(c);fb.style.display=c?\'grid\':\'none\'}}catch(e){console.warn(\'Notificações:\',e.message)}}\nasync function loadNotifications(){try{const r=await socialRequest(\'/api/social/notifications\');const list=$(\'notificationList\');list.innerHTML=r.notifications.length?r.notifications.map(n=>`<button class="notification-item ${n.read_at?\'\':\'unread\'}" onclick="openNotification(${n.id},${n.actor_id||0},\'${n.kind}\')">${n.actor_avatar?`<span class="notification-icon notification-avatar"><img src="${n.actor_avatar}" alt=""></span>`:`<span class="notification-icon">${n.kind===\'friend_request\'?\'👥\':n.kind===\'friend_accepted\'?\'🤝\':n.kind===\'message\'?\'💬\':n.kind===\'comment\'?\'🗨️\':\'❤️\'}</span>`}<span class="notification-copy"><b>${esc(n.actor_name||\'ZYRA\')}</b><p>${esc(n.preview||n.body)}</p><small>${esc(n.time_label||\'\')}</small></span>${n.read_at?\'\':\'<i class="notification-dot"></i>\'}</button>`).join(\'\'):\'<div class="empty">Ainda não tens notificações. Quando alguém interagir contigo, vais encontrar o aviso aqui.</div>\';refreshNotificationBadges()}catch(e){$(\'notificationList\').innerHTML=\'<div class="empty">\'+esc(e.message)+\'</div>\'}}\nasync function openNotification(id,actorId,kind){try{await socialRequest(\'/api/social/notifications/read\',\'POST\',{id});if(kind===\'friend_request\')go(\'friends\');else if(kind===\'message\'&&actorId)openChat(actorId);else if(actorId)viewUserProfile(actorId);else loadNotifications();refreshNotificationBadges()}catch(e){toast(e.message)}}\nasync function markAllNotificationsRead(){try{await socialRequest(\'/api/social/notifications/read\',\'POST\',{all:true});await loadNotifications();toast(\'Notificações marcadas como lidas.\')}catch(e){toast(e.message)}}\nasync function loadSocialFeed(){\n  try{const r=await socialRequest(\'/api/social/feed\');$(\'feed\').innerHTML=r.posts.length?r.posts.map(socialPostCard).join(\'\'):\'<div class="empty">Ainda não há publicações da comunidade. Sê a primeira pessoa a partilhar algo!</div>\'}\n  catch(e){$(\'feed\').innerHTML=\'<div class="empty">\'+esc(e.message)+\'</div>\'}\n}\nasync function setSocialReaction(id,reaction){try{await socialRequest(\'/api/social/reaction\',\'POST\',{post_id:id,reaction});await loadSocialFeed();if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();refreshNotificationBadges()}catch(e){toast(e.message)}}\nfunction toggleSocialReactionPicker(id){const picker=$(\'reaction-picker-\'+id);if(picker)picker.style.display=picker.style.display===\'none\'?\'flex\':\'none\'}\nasync function socialComment(id){const input=$(\'socialComment-\'+id);if(!input)return;const text=input.value.trim();if(!text)return;input.disabled=true;try{await socialRequest(\'/api/social/comment\',\'POST\',{post_id:id,text});await loadSocialFeed();if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();const box=$(\'comments-social-\'+id);if(box)box.style.display=\'block\';const freshInput=$(\'socialComment-\'+id);if(freshInput)freshInput.focus();toast(\'Comentário publicado.\');refreshNotificationBadges()}catch(e){toast(e.message)}finally{const freshInput=$(\'socialComment-\'+id);if(freshInput)freshInput.disabled=false}}\nlet activeChatId=null;\nasync function viewUserProfile(id){\n  try{\n    const r=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(id));\n    const p=r.profile;\n    $(\'publicName\').textContent=p.name;\n    $(\'publicBio\').textContent=p.bio||(p.info_visible?\'Ainda não adicionou uma biografia.\':\'Informações pessoais privadas.\');\n    $(\'publicCity\').textContent=p.city||(p.info_visible?\'Localização não indicada\':\'Privado\');\n    const presenceEl=$(\'publicPresence\');if(presenceEl){presenceEl.innerHTML=p.online?\'<span class="presence-dot online"></span>Online\':\'<span class="presence-dot"></span>Offline\'}\n    $(\'publicFriends\').textContent=p.friend_count||0;\n    $(\'publicAvatar\').innerHTML=p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase());\n    $(\'publicCover\').style.backgroundImage=p.cover?`url("${p.cover}")`:\'\';\n    $(\'publicActions\').innerHTML=p.is_me?\'<button class="primary" onclick="go(\\\'profile\\\')">Editar o meu perfil</button>\':(p.is_friend?`<button class="primary" onclick="openChat(${p.id},${jsString(p.name)})">✉ Enviar SMS</button>`:\'<span class="small">Adiciona esta pessoa para poderes conversar.</span>\');\n    $(\'publicPosts\').innerHTML=p.posts.length?p.posts.map(post=>socialPostCard({...post,owner_id:p.id,name:p.name,avatar:p.avatar})).join(\'\'):\'<div class="empty">Este utilizador ainda não tem publicações.</div>\';\n    go(\'publicProfile\');\n  }catch(e){toast(e.message)}\n}\nasync function loadChats(){\n  try{\n    const r=await socialRequest(\'/api/social/chats\');\n    $(\'chatList\').innerHTML=r.chats.length?r.chats.map(c=>`<button class="chatRow" onclick="openChat(${c.id},${jsString(c.name)})"><span class="avatar ${c.online?\'is-online\':\'\'}">${c.avatar?`<img class="chatAvatarPhoto" src="${c.avatar}" alt="">`:esc(c.name.slice(0,1).toUpperCase())}</span><span class="chatRow-main"><span class="chatRow-name"><b>${esc(c.name)}</b><small class="chatRow-time">${esc(c.time_label||\'\')}</small></span><span class="chatRow-preview">${esc(c.last_message||\'Nova conversa\')}</span></span><span class="chatRow-end">${c.unread?`<span class="chat-unread">${c.unread}</span>`:\'\'}</span></button>`).join(\'\'):\'<div class="empty">Ainda não tens conversas. Abre o perfil de um amigo e toca em SMS para começar.</div>\';\n  }catch(e){$(\'chatList\').innerHTML=`<div class="empty">${esc(e.message)}</div>`}\n}\nlet chatRefreshTimer=null;\nfunction setChatFocusLayout(enabled){const screen=$(\'messages\');if(screen)screen.classList.toggle(\'chat-open\',!!enabled);const nav=document.querySelector(\'.bottom\');if(nav)nav.classList.toggle(\'chat-hidden\',!!enabled)}\nasync function openChat(id,name){\n  setChatFocusLayout(true);\n  activeChatId=id;\n  go(\'messages\',document.querySelector(\'.navbtn[aria-label="Conversas"]\'));\n  $(\'chatList\').style.display=\'none\';$(\'chatThread\').style.display=\'block\';$(\'chatTitle\').textContent=name||\'Conversa\';\n  const avatar=$(\'chatAvatar\');if(avatar)avatar.textContent=(name||\'Z\').slice(0,1).toUpperCase();\n  if(chatRefreshTimer)clearInterval(chatRefreshTimer);\n  await refreshMessages();await refreshChatPresence();\n  chatRefreshTimer=setInterval(()=>{if(activeChatId&&document.visibilityState===\'visible\'){refreshMessages(true);refreshChatPresence()}},4000);\n}\nasync function refreshChatPresence(){if(!activeChatId)return;try{const r=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(activeChatId));const p=r.profile;const el=$(\'chatPresence\');if(el)el.innerHTML=p.online?\'<span class="presence-dot online"></span>Online\':\'<span class="presence-dot"></span>Offline\';const avatar=$(\'chatAvatar\');if(avatar)avatar.innerHTML=p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase())}catch(e){const el=$(\'chatPresence\');if(el)el.textContent=\'Estado indisponível\'}}\nfunction toggleMessageEmojiPicker(){const picker=$(\'messageEmojiPicker\');if(picker)picker.style.display=picker.style.display===\'none\'?\'flex\':\'none\'}\nfunction insertMessageEmoji(emoji=\'😊\'){const input=$(\'messageInput\');if(!input)return;const start=input.selectionStart??input.value.length,end=input.selectionEnd??input.value.length;input.value=input.value.slice(0,start)+emoji+input.value.slice(end);const pos=start+emoji.length;input.setSelectionRange(pos,pos);input.focus();const picker=$(\'messageEmojiPicker\');if(picker)picker.style.display=\'none\'}\nfunction previewMessageImage(){const file=$(\'messageImage\').files[0];$(\'messageImagePreview\').textContent=file?\'Fotografia selecionada: \'+file.name:\'\'}\nasync function refreshMessages(silent=false){\n  if(!activeChatId)return;\n  try{\n    const r=await socialRequest(\'/api/social/messages?user_id=\'+encodeURIComponent(activeChatId));\n    $(\'chatTitle\').textContent=r.user.name;\n    $(\'messageList\').innerHTML=r.messages.length?r.messages.map(m=>`<div class="bubble ${m.mine?\'mine\':\'\'}">${m.image?`<img class="message-photo" src="${m.image}" alt="Fotografia enviada">`:\'\'}${m.body?`<div>${esc(m.body)}</div>`:\'\'}<small>${esc(m.time)}</small>${m.mine?`<span class="message-status">${m.read_at?\'Visualizada\':\'Enviada\'}</span>`:\'\'}</div>`).join(\'\'):\'<div class="empty">Esta conversa começou agora. Envia a primeira mensagem!</div>\';\n    $(\'messageList\').scrollTop=$(\'messageList\').scrollHeight;\n    if(!silent)await loadChats();\n  }catch(e){if(!silent){toast(e.message);closeChat()}}\n}\nasync function sendDirectMessage(){\n  const input=$(\'messageInput\'),text=input.value.trim(),file=$(\'messageImage\').files[0];if((!text&&!file)||!activeChatId)return;\n  input.disabled=true;\n  try{const image=await fileData(file);await socialRequest(\'/api/social/messages\',\'POST\',{user_id:activeChatId,text,image});input.value=\'\';$(\'messageImage\').value=\'\';$(\'messageImagePreview\').textContent=\'\';await refreshMessages();await loadChats()}\n  catch(e){toast(e.message)}finally{input.disabled=false;input.focus()}\n}\nfunction closeChat(){setChatFocusLayout(false);activeChatId=null;if(chatRefreshTimer){clearInterval(chatRefreshTimer);chatRefreshTimer=null}$(\'chatThread\').style.display=\'none\';$(\'chatList\').style.display=\'block\';loadChats()}\n\nasync function searchPeople(){const q=$(\'peopleSearch\').value.trim();if(!q){$(\'peopleResults\').className=\'empty\';$(\'peopleResults\').textContent=\'Escreve para encontrar pessoas na ZYRA.\';return}try{const r=await socialRequest(\'/api/social/users?q=\'+encodeURIComponent(q));$(\'peopleResults\').className=r.users.length?\'\':\'empty\';$(\'peopleResults\').innerHTML=r.users.length?r.users.map(u=>`<div class="rowline"><button class="people-result-avatar" onclick="viewUserProfile(${u.id})" aria-label="Abrir perfil de ${esc(u.name)}">${u.avatar?`<img src="${u.avatar}" alt="">`:esc(u.name.slice(0,1).toUpperCase())}</button><span style="flex:1;min-width:0"><button class="nameLink" onclick="viewUserProfile(${u.id})">${esc(u.name)}</button><small class="small" style="display:block"><span class="presence-dot ${u.online?\'online\':\'\'}"></span>${u.online?\'Online\':\'Offline\'}</small></span>${u.is_friend?`<button class="miniAction" onclick="openChat(${u.id},${jsString(u.name)})">SMS</button>`:u.received_status===\'pending\'?\'<b class="small">Pedido recebido</b>\':u.sent_status===\'pending\'?\'<b class="small">Pedido enviado</b>\':`<button class="primary" onclick="sendFriendRequest(${u.id})">Adicionar</button>`}<button class="miniAction" onclick="viewUserProfile(${u.id})">Ver perfil</button></div>`).join(\'\'):\'Nenhuma conta encontrada.\'}catch(e){$(\'peopleResults\').textContent=e.message}}\nasync function sendFriendRequest(id){try{const r=await socialRequest(\'/api/social/friend-request\',\'POST\',{user_id:id});toast(r.accepted?\'Pedido aceite. Agora são amigos!\':\'Pedido de amizade enviado.\');searchPeople();loadFriends();refreshNotificationBadges()}catch(e){toast(e.message)}}\nasync function loadFriends(){try{const r=await socialRequest(\'/api/social/friends\');$(\'friendRequests\').className=r.requests.length?\'\':\'empty\';$(\'friendRequests\').innerHTML=r.requests.length?r.requests.map(u=>`<div class="rowline"><span style="flex:1"><b>${esc(u.name)}</b><small class="small" style="display:block">Pedido de amizade</small></span><button class="primary" onclick="respondFriend(${u.id},true)">Aceitar</button><button onclick="respondFriend(${u.id},false)">Recusar</button></div>`).join(\'\'):\'Não tens pedidos pendentes.\';$(\'friendList\').className=r.friends.length?\'\':\'empty\';$(\'friendList\').innerHTML=r.friends.length?r.friends.map(u=>`<div class="rowline"><button class="avatar avatarTap" onclick="viewUserProfile(${u.id})">${esc(u.name.slice(0,1).toUpperCase())}</button><span style="flex:1;min-width:0"><button class="nameLink" onclick="viewUserProfile(${u.id})">${esc(u.name)}</button><small class="small" style="display:block">Na comunidade ZYRA</small></span><button class="miniAction" onclick="viewUserProfile(${u.id})">Perfil</button><button class="primary" onclick="openChat(${u.id},${jsString(u.name)})">SMS</button></div>`).join(\'\'):\'Ainda não tens amigos. Pesquisa pessoas para começar.\'}catch(e){$(\'friendRequests\').textContent=e.message;$(\'friendList\').textContent=e.message}}\nasync function respondFriend(id,accept){try{await socialRequest(\'/api/social/respond\',\'POST\',{request_id:id,accept});toast(accept?\'Pedido aceite!\':\'Pedido recusado.\');loadFriends();loadNotifications()}catch(e){toast(e.message)}}\n\nfunction persist(){\n  try{localStorage.setItem(storeKey,JSON.stringify(data))}catch(e){toast(\'Armazenamento local cheio.\')}\n  const payload={...data,preferences:prefs||{}};\n  fetch(\'/api/state\',{method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify(payload)})\n    .then(r=>{if(!r.ok)throw new Error(\'Falha ao guardar na base de dados\')})\n    .catch(()=>toast(\'Não foi possível sincronizar com a base de dados. Verifica se o servidor está ligado.\'));\n}function go(id,el){document.querySelectorAll(\'.screen\').forEach(s=>s.classList.toggle(\'active\',s.id===id));document.querySelectorAll(\'.tab,.navbtn,.zyraMini\').forEach(x=>x.classList.toggle(\'active\',x.dataset.screen===id));if(el&&!el.dataset.screen)el.classList.add(\'active\');window.scrollTo({top:0,behavior:\'smooth\'});if(id===\'profile\'){renderProfile();}if(id===\'saved\')renderSaved();if(id===\'friends\')loadFriends();if(id===\'messages\'&&!activeChatId)loadChats();if(id===\'home\')loadSocialFeed();if(id===\'alerts\')loadNotifications();if(id===\'stats\')openZYRAAdmin()}\nfunction openCreate(){closeModal(\'createModal\');$(\'createChoiceModal\').classList.add(\'show\')}function openStoryCreate(){$(\'storyModal\').classList.add(\'show\')}function closeModal(id){$(id).classList.remove(\'show\')}\nfunction toast(msg){const t=$(\'toast\');t.textContent=msg;t.style.display=\'block\';clearTimeout(window.toastTimer);window.toastTimer=setTimeout(()=>t.style.display=\'none\',2600)}\nfunction fileData(file){return new Promise((resolve,reject)=>{if(!file){resolve(\'\');return}const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=reject;r.readAsDataURL(file)})}\nfunction avatarHTML(name){return data.avatar?\'<div class="avatar"><img src="\'+data.avatar+\'"></div>\':\'<div class="avatar">\'+(name||\'C\').slice(0,1).toUpperCase()+\'</div>\'}\nfunction postCard(p){const own=p.owner===\'me\';const saved=data.saved.includes(p.id);return `<article class="post" data-id="${p.id}"><div class="posthead">${own?avatarHTML(data.name):\'<div class="avatar">\'+p.name.slice(0,1)+\'</div>\'}<div class="meta"><b>${esc(own?data.name:p.name)}</b><div class="muted">${esc(p.time||\'Agora\')} · 🌐 Público</div></div><button class="dots" onclick="postMenu(\'${p.id}\')">•••</button><button class="post-menu-trigger" aria-label="Mais opções da publicação" title="Mais opções" onclick="togglePostMenu(event,${p.id})">⋮</button><div class="post-menu" id="post-menu-${p.id}"><button onclick="saveSocialPost(${p.id},this)">☆ Guardar publicação</button><button onclick="copySocialPostLink(${p.id})">🔗 Copiar ligação</button>${currentUser&&Number(currentUser.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${p.id})">✎ Editar publicação</button><button class="danger" onclick="deleteSocialPost(${p.id})">⌫ Apagar publicação</button>`:`<button onclick="reportSocialPost(${p.id})">⚑ Denunciar publicação</button><button class="danger" onclick="blockSocialPostAuthor(${p.owner_id})">⊘ Bloquear utilizador</button>`}</div></div><p class="posttext">${esc(p.text||\'\')}</p>${p.image?\'<img class="postimg" src="\'+p.image+\'">\':\'<div class="postplaceholder">ZYRA · PARTILHA A TUA CRIATIVIDADE</div>\'}<div class="postactions"><button class="${liked.has(p.id)?\'on\':\'\'}" onclick="likePost(\'${p.id}\',this)">♡ ${p.likes||0} Curtir</button><button onclick="toggleComments(\'${p.id}\')">▢ Comentar</button><button onclick="sharePost(\'${p.id}\')">↗ Partilhar</button><button class="${saved?\'on\':\'\'}" onclick="savePost(\'${p.id}\')">${saved?\'★ Guardado\':\'☆ Guardar\'}</button></div><div class="comments" id="comments-${p.id}" style="display:none">${(p.comments||[]).map(c=>\'<div class="commentline"><b>\'+esc(c.name)+\':</b> \'+esc(c.text)+\'</div>\').join(\'\')}<div class="commentform"><input id="commentInput-${p.id}" placeholder="Escreve um comentário..."><button onclick="addComment(\'${p.id}\')">Enviar</button></div></div></article>`}\nfunction allPosts(){return [...data.posts,...defaults]}\nfunction renderFeed(){loadSocialFeed()}\nasync function publish(){const text=$(\'postText\').value.trim(),file=$(\'postFile\').files[0];if(!text&&!file){toast(\'Escreve algo ou escolhe uma imagem.\');return}try{const img=await fileData(file);await socialRequest(\'/api/social/posts\',\'POST\',{text,image:img});$(\'postText\').value=\'\';$(\'postFile\').value=\'\';closeModal(\'createModal\');go(\'home\');await loadSocialFeed();toast(\'Publicação partilhada com a comunidade ZYRA.\')}catch(e){toast(e.message)}}\nfunction likePost(id,btn){if(liked.has(id))liked.delete(id);else liked.add(id);const p=allPosts().find(x=>x.id===id);if(p){p.likes=Math.max(0,(p.likes||0)+(liked.has(id)?1:-1));persist()}renderFeed()}\nfunction toggleComments(id){const key=String(id);const c=$(key.startsWith(\'comments-\')?key:\'comments-\'+key);if(c)c.style.display=c.style.display===\'none\'?\'block\':\'none\'}\nfunction addComment(id){const input=$(\'commentInput-\'+id),v=input.value.trim();if(!v)return;const p=data.posts.find(x=>x.id===id)||defaults.find(x=>x.id===id);if(!p.comments)p.comments=[];p.comments.push({name:data.name,text:v});persist();renderFeed();$(\'comments-\'+id).style.display=\'block\'}\nfunction savePost(id){data.saved.includes(id)?data.saved=data.saved.filter(x=>x!==id):data.saved.push(id);persist();renderFeed();toast(\'Lista de publicações guardadas atualizada.\')}\nfunction renderSaved(){const items=data.saved.map(id=>allPosts().find(p=>p.id===id)).filter(Boolean);$(\'savedPosts\').className=items.length?\'\':\'empty\';$(\'savedPosts\').innerHTML=items.length?items.map(postCard).join(\'\'):\'As publicações que guardares aparecerão aqui.\'}\nfunction sharePost(id){const p=allPosts().find(x=>x.id===id);if(navigator.share)navigator.share({title:\'ZYRA\',text:p?.text||\'Vê esta publicação na ZYRA\'}).catch(()=>{});else toast(\'Partilha disponível quando a aplicação estiver online.\')}\nasync function postMenu(id){const p=data.posts.find(x=>x.id===id);if(!p){toast(\'Esta publicação pertence ao conteúdo de demonstração.\');return}if(await zyraConfirm(\'Apagar publicação\',\'Tens a certeza de que queres apagar esta publicação? Esta ação não pode ser desfeita.\',\'Apagar\',true)){data.posts=data.posts.filter(x=>x.id!==id);persist();renderFeed();toast(\'Publicação apagada.\')}}\nfunction addStory(){const text=$(\'storyText\').value.trim(),file=$(\'storyFile\').files[0];if(!text&&!file){toast(\'Escreve algo ou escolhe uma imagem.\');return}fileData(file).then(img=>{data.stories.unshift({text,image:img});persist();renderStories();closeModal(\'storyModal\');$(\'storyText\').value=\'\';$(\'storyFile\').value=\'\';toast(\'História adicionada neste dispositivo.\')})}\nfunction renderStories(){const base=[{text:\'Adicionar história\',add:true},...data.stories.map((s,i)=>({...s,label:data.name+\' · \'+(i+1)})),{text:\'Caiper Tugano\',label:\'Caiper Tugano\'}, {text:\'Oportunidades\',label:\'Oportunidades\'}, {text:\'Yuna\',label:\'Yuna\'}];$(\'stories\').innerHTML=base.map((s,i)=>`<div class="story" ${s.image?\'style="background-image:url(\'+s.image+\') !important"\':\'\'} onclick="${s.add?\'openStoryCreate()\':"viewStory("+JSON.stringify(s.text||s.label)+")"}"><span class="count">${s.add?\'＋\':i}</span><strong>${esc(s.label||s.text)}</strong></div>`).join(\'\')}\nfunction viewStory(t){$(\'storyViewer\').textContent=t;$(\'viewModal\').classList.add(\'show\')}\nfunction editProfile(){$(\'editName\').value=data.name;$(\'editBio\').value=data.bio;$(\'editCity\').value=data.city;$(\'editModal\').classList.add(\'show\')}\nasync function cancelProfileEdit(){const changed=$(\'editName\').value!==data.name||$(\'editBio\').value!==data.bio||$(\'editCity\').value!==data.city||$(\'editAvatar\').files.length||$(\'editCover\').files.length;if(changed&&!await zyraConfirm(\'Descartar alterações\',\'Tens alterações por guardar no perfil. Queres descartá-las?\',\'Descartar\',true))return;$(\'editAvatar\').value=\'\';$(\'editCover\').value=\'\';closeModal(\'editModal\')}\nasync function saveProfile(){\n  const name=$(\'editName\').value.trim();\n  if(!name||name.length<2||name.length>60){toast(\'O nome deve ter entre 2 e 60 caracteres.\');return}\n  try{\n    const [a,c]=await Promise.all([fileData($(\'editAvatar\').files[0]),fileData($(\'editCover\').files[0])]);\n    const previous={...data};\n    data.name=name;data.bio=$(\'editBio\').value.trim();data.city=$(\'editCity\').value.trim();\n    if(a)data.avatar=a;if(c)data.cover=c;\n    const payload={...data,preferences:prefs||{}};\n    const response=await fetch(\'/api/state\',{method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify(payload)});\n    const result=await response.json().catch(()=>({}));\n    if(!response.ok)throw new Error(result.error||\'Não foi possível guardar o perfil.\');\n    if(currentUser)currentUser.name=name;\n    persist();updateProfile();await renderProfile();\n    $(\'editAvatar\').value=\'\';$(\'editCover\').value=\'\';closeModal(\'editModal\');\n    toast(\'Perfil atualizado e sincronizado com a conta.\');\n  }catch(e){toast(e.message||\'Erro ao guardar o perfil.\');}\n}\nfunction updateProfile(){\n  $(\'profileName\').textContent=data.name;$(\'bioText\').textContent=data.bio||\'Ainda não adicionaste uma biografia.\';\n  $(\'profileCity\').textContent=data.city?\'📍 \'+data.city:\'📍 Localização não indicada\';\n  $(\'profileAccountLabel\').textContent=currentUser?.id?\'Membro ZYRA #\'+currentUser.id:\'Membro ZYRA\';\n  $(\'menuName\').textContent=data.name;\n  $(\'profileAvatar\').innerHTML=data.avatar?\'<img src="\'+data.avatar+\'" alt="Fotografia do perfil">\':esc(data.name.slice(0,1).toUpperCase());\n  $(\'miniAvatar\').innerHTML=data.avatar?\'<img src="\'+data.avatar+\'" alt="">\':esc(data.name.slice(0,1).toUpperCase());\n  $(\'menuAvatar\').innerHTML=data.avatar?\'<img src="\'+data.avatar+\'" alt="">\':esc(data.name.slice(0,1).toUpperCase());\n  $(\'profileCover\').style.backgroundImage=data.cover?\'url("\'+data.cover+\'")\':\'\';\n  const aud={public:\'Público\',friends:\'Amigos\',private:\'Só eu\'};\n  $(\'profileAudienceLabel\').textContent=aud[prefs.audience]||\'Público\';$(\'profileFriendRequestsLabel\').textContent=prefs.friendRequests?\'Ativos\':\'Desativados\';\n  if($(\'profileEmail\'))$(\'profileEmail\').textContent=currentUser?.email||\'E-mail não disponível\';\n  if($(\'profileAccountId\'))$(\'profileAccountId\').textContent=currentUser?.id||\'—\';\n  if($(\'profileVisibility\'))$(\'profileVisibility\').textContent=aud[prefs.profileInfoAudience]||\'Público\';\n}\nlet activeProfileFilter=\'all\';\nasync function renderProfile(){\n  if(!currentUser)return;\n  try{\n    const r=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(currentUser.id));const p=r.profile;\n    const socialPosts=p.posts||[];let loops=p.loops||[];const legacyPosts=(data.posts||[]).filter(post=>post.owner===\'me\');\n    const all=socialPosts.map(post=>({...post,owner_id:currentUser.id,name:p.name,avatar:p.avatar}));\n    let visible=all;\n    if(activeProfileFilter===\'photo\')visible=all.filter(post=>!!post.image);\n    const total=socialPosts.length+legacyPosts.length;\n    $(\'profileFriendCount\').textContent=p.friend_count||0;$(\'profilePostCount\').textContent=total;\n    const totalReactions=all.reduce((n,post)=>n+Object.values(post.reaction_counts||{}).reduce((a,v)=>a+(Number(v)||0),0),0);\n    const stat=$(\'profileEngagementCount\');if(stat)stat.textContent=totalReactions;const loopStat=$(\'profileLoopCount\');if(loopStat)loopStat.textContent=loops.length;\n    const legacyVisible=activeProfileFilter===\'all\'?legacyPosts:activeProfileFilter===\'photo\'?legacyPosts.filter(post=>!!post.image):[];\n    let html=\'\';\n    if(activeProfileFilter===\'loop\'){\n      const loopResult=await socialRequest(\'/api/social/loops?user_id=\'+encodeURIComponent(currentUser.id));loops=loopResult.loops||[];\n      html=loops.map(renderLoopCard).join(\'\');\n      $(\'profilePosts\').className=html?\'\':\'empty\';$(\'profilePosts\').innerHTML=html||\'Ainda não tens Loops. Toca em “Criar Loop” para publicar o teu primeiro vídeo.\';\n      return;\n    }\n    html=visible.map(socialPostCard).join(\'\')+legacyVisible.map(postCard).join(\'\');\n    $(\'profilePosts\').className=html?\'\':\'empty\';$(\'profilePosts\').innerHTML=html||(activeProfileFilter===\'photo\'?\'Ainda não tens fotografias publicadas.\':\'As tuas publicações aparecerão aqui.\');\n  }catch(e){$(\'profilePosts\').className=\'empty\';$(\'profilePosts\').textContent=e.message}\n}\nfunction renderLoopCard(loop){\n  const safeVideo=String(loop.video_data||\'\');\n  return `<article class="loop-card" data-loop-id="${loop.id}"><div class="loop-loading" id="loop-loading-${loop.id}"><span class="loop-spinner"></span><span>A carregar Loop...</span></div><video controls playsinline preload="metadata" src="${safeVideo}" onloadedmetadata="document.getElementById(\'loop-loading-${loop.id}\')?.remove()" onwaiting="document.getElementById(\'loop-loading-${loop.id}\')?.classList.remove(\'hidden\')" onerror="document.getElementById(\'loop-loading-${loop.id}\')?.innerHTML=\'Não foi possível carregar este vídeo.\'"></video>${loop.caption?`<div class="loop-caption">${esc(loop.caption)}</div>`:\'\'}<div class="loop-meta"><span>▶ Loop · ${esc(loop.time||\'\')}</span><button class="miniAction" onclick="deleteLoop(${loop.id})">Apagar</button></div></article>`;\n}\nfunction openLoopPicker(){const el=$(\'loopFileInput\');if(el)el.click()}\nasync function uploadLoop(input){\n  const file=input.files&&input.files[0];if(!file)return;\n  const allowed=[\'video/mp4\',\'video/webm\',\'video/quicktime\'];\n  if(!allowed.includes(file.type)){toast(\'Escolhe um vídeo MP4, WebM ou MOV.\');input.value=\'\';return}\n  if(file.size>9*1024*1024){toast(\'O vídeo deve ter no máximo 9 MB nesta versão.\');input.value=\'\';return}\n  const status=document.createElement(\'div\');status.className=\'loop-upload-status\';status.id=\'loopUploadStatus\';status.textContent=\'A preparar o vídeo...\';$(\'profilePosts\').prepend(status);\n  try{\n    const video=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onprogress=e=>{if(e.lengthComputable)status.textContent=\'A preparar vídeo: \'+Math.round(e.loaded/e.total*100)+\'%\'};reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(new Error(\'Falha ao ler o vídeo.\'));reader.readAsDataURL(file)});\n    const caption=prompt(\'Escreve uma descrição para o teu Loop (opcional):\')||\'\';status.textContent=\'A enviar e guardar o Loop...\';\n    await socialRequest(\'/api/social/loops\',\'POST\',{video,caption,mime_type:file.type});\n    activeProfileFilter=\'loop\';go(\'profile\');document.querySelectorAll(\'[data-profile-filter]\').forEach(el=>el.classList.toggle(\'active\',el.dataset.profileFilter===\'loop\'));await renderProfile();toast(\'Loop publicado no teu perfil.\');\n  }catch(e){status.textContent=e.message;toast(e.message)}finally{input.value=\'\'}\n}\nasync function deleteLoop(id){if(!await zyraConfirm(\'Apagar Loop\',\'Queres apagar este vídeo do teu perfil?\', \'Apagar\', true))return;try{await socialRequest(\'/api/social/loops/delete\',\'POST\',{loop_id:id});await renderProfile();toast(\'Loop apagado.\')}catch(e){toast(e.message)}}\nfunction profileFilter(f,button){activeProfileFilter=f;document.querySelectorAll(\'[data-profile-filter]\').forEach(el=>el.classList.toggle(\'active\',el===button));renderProfile()}\nasync function searchAll(){const q=$(\'searchInput\').value.trim();if(!q){$(\'searchResults\').className=\'empty\';$(\'searchResults\').textContent=\'Pesquisa pessoas e publicações da comunidade ZYRA.\';return}try{const r=await socialRequest(\'/api/social/users?q=\'+encodeURIComponent(q));const users=r.users.map(u=>`<div class="rowline"><button class="people-result-avatar" onclick="viewUserProfile(${u.id})">${u.avatar?`<img src="${u.avatar}" alt="">`:esc(u.name.slice(0,1).toUpperCase())}</button><span style="flex:1;min-width:0"><button class="nameLink" onclick="viewUserProfile(${u.id})">${esc(u.name)}</button><small class="small" style="display:block">Na comunidade ZYRA</small></span><button class="miniAction" onclick="viewUserProfile(${u.id})">Ver perfil</button>${u.is_friend?`<button class="primary" onclick="openChat(${u.id},${jsString(u.name)})">SMS</button>`:\'\'}</div>`).join(\'\');const feed=await socialRequest(\'/api/social/feed\');const posts=feed.posts.filter(p=>(p.text+\' \'+p.name).toLowerCase().includes(q.toLowerCase())).map(socialPostCard).join(\'\');$(\'searchResults\').className=(users||posts)?\'\':\'empty\';$(\'searchResults\').innerHTML=(users?\'<b> Pessoas</b>\'+users:\'\')+(posts?\'<b> Publicações</b>\'+posts:\'\')||\'Nenhum resultado encontrado.\'}catch(e){$(\'searchResults\').textContent=e.message}}\nfunction shareProfile(){toast(\'Perfil pronto para partilhar quando estiver online.\')}\nfunction demoChat(){const v=prompt(\'Escreve uma mensagem de teste:\');if(v) {$(\'chatList\').className=\'card\';$(\'chatList\').textContent=data.name+\': \'+v+\' · Mensagem guardada apenas nesta demonstração.\'}}\nfunction esc(s){return String(s??\'\').replace(/[&<>"\']/g,c=>({\'&\':\'&amp;\',\'<\':\'&lt;\',\'>\':\'&gt;\',\'"\':\'&quot;\',"\'":\'&#39;\'}[c]))}\nfunction jsString(s){return JSON.stringify(String(s??\'\')).replace(/&/g,\'&amp;\').replace(/</g,\'&lt;\').replace(/>/g,\'&gt;\').replace(/"/g,\'&quot;\').replace(/\'/g,\'&#39;\')}\n\nconst prefKey=\'zyra_preferences_v1\';\nlet prefs={dark:true,notifications:true,autoplay:false,dataSaver:false,language:\'pt\',audience:\'public\',profileInfoAudience:\'public\',friendRequests:true,notifyReactions:true,notifyComments:true,notifyReplies:true,notifyMessages:true,notifyFriendRequests:true,notifyFriendAccepted:true};\ntry{prefs={...prefs,...JSON.parse(localStorage.getItem(prefKey)||\'{}\')}}catch(e){}\nfunction savePreference(key,value){\n  prefs[key]=value;\n  try{localStorage.setItem(prefKey,JSON.stringify(prefs))}catch(e){}\n  persist();\n  if(key===\'dark\') document.body.classList.toggle(\'zyra-light\',!value);\n  if(key===\'language\') document.documentElement.lang=value;\n  const aud={public:\'Público\',friends:\'Amigos\',private:\'Só eu\'};if($(\'profileAudienceLabel\'))$(\'profileAudienceLabel\').textContent=aud[prefs.audience]||\'Público\';if($(\'profileFriendRequestsLabel\'))$(\'profileFriendRequestsLabel\').textContent=prefs.friendRequests?\'Ativos\':\'Desativados\';if($(\'profileVisibility\'))$(\'profileVisibility\').textContent=aud[prefs.audience]||\'Público\';\n  toast(\'Preferência guardada neste dispositivo.\');\n}\nfunction loadPreferences(){\n  const ids={dark:\'prefDark\',notifications:\'prefNotifications\',autoplay:\'prefAutoplay\',dataSaver:\'prefDataSaver\',friendRequests:\'prefFriendRequests\',notifyReactions:\'prefNotifyReactions\',notifyComments:\'prefNotifyComments\',notifyReplies:\'prefNotifyReplies\',notifyMessages:\'prefNotifyMessages\',notifyFriendRequests:\'prefNotifyFriendRequests\',notifyFriendAccepted:\'prefNotifyFriendAccepted\'};\n  Object.entries(ids).forEach(([key,id])=>{const el=$(id);if(el)el.checked=!!prefs[key]});\n  [\'language\',\'audience\',\'profileInfoAudience\'].forEach(key=>{const el=$(\'pref\'+key[0].toUpperCase()+key.slice(1));if(el)el.value=prefs[key]});\n  document.body.classList.toggle(\'zyra-light\',!prefs.dark);\n  const aud={public:\'Público\',friends:\'Amigos\',private:\'Só eu\'};if($(\'profileAudienceLabel\'))$(\'profileAudienceLabel\').textContent=aud[prefs.audience]||\'Público\';if($(\'profileFriendRequestsLabel\'))$(\'profileFriendRequestsLabel\').textContent=prefs.friendRequests?\'Ativos\':\'Desativados\';\n  document.documentElement.lang=prefs.language||\'pt\';\n}\nfunction showSettingInfo(title,message){\n  alert(title+\'\\\\n\\\\n\'+message);\n}\nfunction exportData(){\n  const payload={exportedAt:new Date().toISOString(),profile:{name:data.name,bio:data.bio,city:data.city},posts:data.posts,stories:data.stories,saved:data.saved,preferences:prefs};\n  const blob=new Blob([JSON.stringify(payload,null,2)],{type:\'application/json\'});\n  const url=URL.createObjectURL(blob);const a=document.createElement(\'a\');a.href=url;a.download=\'zyra-meus-dados.json\';a.click();URL.revokeObjectURL(url);\n  toast(\'Exportação dos dados locais iniciada.\');\n}\n\nasync function clearLocalData(){\n  if(!await zyraConfirm(\'Apagar dados deste dispositivo\',\'Esta ação vai limpar as publicações, histórias guardadas localmente e preferências desta conta neste dispositivo. Não pode ser desfeita. Queres continuar?\',\'Apagar dados\',true))return;\n  localStorage.removeItem(storeKey);localStorage.removeItem(prefKey);\n  data={name:currentUser?.name||\'Utilizador\',bio:\'Criar, não só pensar.\',city:\'Luanda\',avatar:\'\',cover:\'\',posts:[],saved:[],stories:[]};\n  prefs={dark:true,notifications:true,autoplay:false,dataSaver:false,language:\'pt\',audience:\'public\',friendRequests:true,notifyReactions:true,notifyComments:true,notifyReplies:true,notifyMessages:true,notifyFriendRequests:true,notifyFriendAccepted:true};\n  updateProfile();renderFeed();renderStories();loadPreferences();renderProfile();renderSaved();loadFriends();\n  persist();\n  toast(\'Dados locais reiniciados.\');\n}\n\nfunction toggleAuthMode(){setAuthMode(authMode===\'login\'?\'register\':\'login\');}\nasync function submitAuth(event){\n  event.preventDefault();\n  const button=$(\'authSubmit\');\n  const payload={email:$(\'authEmail\').value.trim(),password:$(\'authPassword\').value};\n  if(authMode===\'register\')payload.name=$(\'authName\').value.trim();\n  button.disabled=true;button.textContent=\'Aguarda...\';$(\'authError\').textContent=\'\';\n  try{\n    const response=await fetch(authMode===\'login\'?\'/api/login\':\'/api/register\',{\n      method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify(payload)\n    });\n    const result=await response.json();\n    if(!response.ok)throw new Error(result.error||\'Não foi possível autenticar.\');\n    await enterZYRA(result.user);\n  }catch(error){\n    console.error(\'ZYRA autenticação:\',error);\n    $(\'authError\').textContent=(error instanceof TypeError || (error.message||\'\').includes(\'fetch\'))\n      ? \'Não foi possível contactar o Python. Volta ao Pydroid 3, executa este ficheiro e mantém o servidor ligado.\'\n      : (error.message||\'Erro de ligação.\');\n  }\n  finally{button.disabled=false;button.textContent=authMode===\'login\'?\'Entrar\':\'Criar conta\'}\n}\nasync function enterZYRA(user){\n  currentUser=user;\n  storeKey=\'zyra_local_v2_\'+user.id;\n  const response=await fetch(\'/api/state\',{credentials:\'same-origin\'});\n  if(!response.ok)throw new Error(\'A conta foi autenticada, mas não foi possível carregar os dados.\');\n  const result=await response.json();\n  data={...data,...result.data};\n  if(result.data.preferences)prefs={...prefs,...result.data.preferences};\n  data.name=user.name||data.name;\n  $(\'zyraApp\').classList.add(\'authenticated\');\n  $(\'authScreen\').style.display=\'none\';\n  updateProfile();renderFeed();renderStories();loadPreferences();renderProfile();renderSaved();loadFriends();loadZYRAGroups();loadChats();loadNotifications();openZYRAAdmin().catch(()=>{});startZYRABackgroundUpdates();\n  toast(\'Sessão iniciada. Bem-vindo à ZYRA!\');\n}\n\nfunction setAuthMode(mode){\n  authMode=mode;\n  $(\'authTitle\').textContent=mode===\'login\'?\'Bem-vindo à ZYRA\':\'Cria a tua conta ZYRA\';\n  $(\'authSubtitle\').textContent=mode===\'login\'?\'Entra na tua conta para continuar.\':\'Junta-te à comunidade ZYRA.\';\n  $(\'authName\').style.display=mode===\'register\'?\'block\':\'none\';\n  $(\'authName\').required=mode===\'register\';\n  $(\'authPassword\').autocomplete=mode===\'login\'?\'current-password\':\'new-password\';\n  $(\'authSubmit\').textContent=mode===\'login\'?\'Entrar\':\'Criar conta\';\n  const forgot=$(\'zyraForgotPassword\');if(forgot)forgot.style.display=mode===\'login\'?\'block\':\'none\';\n  $(\'authSwitch\').textContent=mode===\'login\'?\'Ainda não tens conta? Criar conta\':\'Já tens conta? Iniciar sessão\';\n  $(\'authError\').textContent=\'\';\n}\nasync function switchAccountMode(mode){\n  if(currentUser && !await zyraConfirm(\'Mudar de conta\',\'Vais terminar a sessão atual para \'+(mode===\'register\'?\'criar uma nova conta\':\'entrar noutra conta\')+\'. Queres continuar?\',\'Continuar\',false))return;\n  try{await fetch(\'/api/logout\',{method:\'POST\',credentials:\'same-origin\'})}catch(e){}\n  currentUser=null;\n  $(\'zyraApp\').classList.remove(\'authenticated\');\n  $(\'authScreen\').style.display=\'flex\';\n  $(\'authEmail\').value=\'\';$(\'authPassword\').value=\'\';$(\'authName\').value=\'\';\n  setAuthMode(mode);\n  window.scrollTo({top:0,behavior:\'smooth\'});\n}\nfunction showAccountProtection(){\n  alert(\'PROTEÇÃO DA CONTA ZYRA\\\\n\\\\n• As palavras-passe são guardadas como hash com salt, não em texto simples.\\\\n• A sessão usa um token guardado como hash na base de dados.\\\\n• Podes terminar a sessão nas configurações.\\\\n• Esta versão funciona localmente no teu telemóvel. Antes de abrir ao público, ainda será necessário alojamento online, HTTPS, recuperação de conta e medidas adicionais de segurança.\');\n}\nfunction showIndividualAccount(){\n  const id=currentUser&&currentUser.id?currentUser.id:\'—\';\n  const email=currentUser&&currentUser.email?currentUser.email:\'—\';\n  alert(\'A TUA CONTA ZYRA\\\\n\\\\nNome: \'+(currentUser?.name||\'Utilizador\')+\'\\\\nE-mail: \'+email+\'\\\\nID da conta: \'+id+\'\\\\n\\\\nCada conta tem o seu próprio espaço de dados no SQLite. As publicações e definições são carregadas a partir da conta autenticada.\');\n}\n\nlet zyraConfirmResolver=null;\nfunction zyraConfirm(title,message,acceptText=\'Confirmar\',danger=false){\n  $(\'confirmTitle\').textContent=title;$(\'confirmMessage\').textContent=message;\n  $(\'confirmAccept\').textContent=acceptText;$(\'confirmAccept\').classList.toggle(\'danger-confirm\',danger);\n  $(\'confirmModal\').classList.add(\'show\');\n  return new Promise(resolve=>{zyraConfirmResolver=resolve;});\n}\nfunction resolveZYRAConfirm(answer){$(\'confirmModal\').classList.remove(\'show\');if(zyraConfirmResolver){const done=zyraConfirmResolver;zyraConfirmResolver=null;done(!!answer)}}\nasync function logoutZYRA(){\n  if(!await zyraConfirm(\'Terminar sessão\',\'Queres mesmo sair da tua conta ZYRA neste dispositivo?\',\'Terminar sessão\',true))return;\n  try{\n    const response=await fetch(\'/api/logout\',{method:\'POST\',credentials:\'same-origin\'});\n    if(!response.ok)throw new Error(\'Não foi possível terminar a sessão. Tenta novamente.\');\n  }catch(e){toast(e.message||\'Erro ao contactar o servidor.\');return}\n  currentUser=null;\n  if(chatRefreshTimer){clearInterval(chatRefreshTimer);chatRefreshTimer=null}\n  activeChatId=null;\n  $(\'zyraApp\').classList.remove(\'authenticated\');\n  $(\'authScreen\').style.display=\'flex\';\n  $(\'authEmail\').value=\'\';$(\'authPassword\').value=\'\';\n  setAuthMode(\'login\');\n  toast(\'Sessão terminada.\');\n}\nasync function initAuth(){\n  try{\n    const response=await fetch(\'/api/me\',{credentials:\'same-origin\'});\n    const result=await response.json();\n    if(response.ok&&result.user){await enterZYRA(result.user)}\n    else{$(\'authScreen\').style.display=\'flex\';$(\'zyraApp\').classList.remove(\'authenticated\')}\n  }catch(error){\n    console.error(\'ZYRA servidor:\',error);\n    $(\'authError\').textContent=\'Servidor Python desligado. Abre o Pydroid 3, executa ZYRA_CORRIGIDA_LOGIN.py e mantém-no em execução.\';\n  }\n}\nlet zyraHeartbeatTimer=null,zyraNotificationTimer=null;\nasync function zyraHeartbeat(){if(!currentUser||document.visibilityState===\'hidden\')return;try{await socialRequest(\'/api/social/presence\',\'POST\',{})}catch(e){console.warn(\'Presença:\',e.message)}}\nfunction startZYRABackgroundUpdates(){if(zyraHeartbeatTimer)clearInterval(zyraHeartbeatTimer);if(zyraNotificationTimer)clearInterval(zyraNotificationTimer);zyraHeartbeat();zyraHeartbeatTimer=setInterval(zyraHeartbeat,25000);zyraNotificationTimer=setInterval(()=>{if(currentUser&&document.visibilityState===\'visible\'){refreshNotificationBadges();if($(\'alerts\')?.classList.contains(\'active\'))loadNotifications();if($(\'messages\')?.classList.contains(\'active\'))loadChats()}},12000)}\ndocument.addEventListener(\'visibilitychange\',()=>{if(document.visibilityState===\'visible\'&&currentUser){zyraHeartbeat();refreshNotificationBadges();loadNotifications()}});\ninitAuth();\n\n\nlet zyraFeedOffset=0,zyraFeedHasMore=true,zyraFeedBusy=false;\nasync function loadSocialFeed(reset=true){\n if(zyraFeedBusy)return;zyraFeedBusy=true;\n try{\n  if(reset){zyraFeedOffset=0;zyraFeedHasMore=true;}\n  const r=await socialRequest(\'/api/social/feed?limit=30&offset=\'+zyraFeedOffset);\n  const html=r.posts.map(socialPostCard).join(\'\');\n  if(reset)$(\'feed\').innerHTML=html||\'<div class="empty">Ainda não há publicações da comunidade. Sê a primeira pessoa a partilhar!</div>\';\n  else if(html)$(\'feed\').insertAdjacentHTML(\'beforeend\',html);\n  zyraFeedOffset+=r.posts.length;zyraFeedHasMore=r.posts.length===30;\n  let more=$(\'zyraLoadMore\');if(more)more.remove();\n  if(zyraFeedHasMore)$(\'feed\').insertAdjacentHTML(\'beforeend\',\'<button id="zyraLoadMore" class="load-more" onclick="loadSocialFeed(false)">Carregar mais publicações</button>\');\n }catch(e){toast(e.message)}finally{zyraFeedBusy=false;}\n}\nasync function editSocialPost(id){\n const card=document.querySelector(\'#comments-social-\'+id)?.closest(\'.post\');\n const p=(window.zyraLastPosts||[]).find(x=>Number(x.id)===Number(id));\n const current=p?.text||card?.querySelector(\'.posttext\')?.textContent||\'\';\n const text=prompt(\'Editar publicação\',current);if(text===null)return;\n const audience=prompt(\'Privacidade: public, friends ou private\',p?.audience||\'public\');if(audience===null)return;\n try{await socialRequest(\'/api/social/posts/edit\',\'POST\',{post_id:id,text,image:p?.image||String(),audience});await loadSocialFeed(true);if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();toast(\'Publicação atualizada.\')}catch(e){toast(e.message)}\n}\nasync function deleteSocialPost(id){if(!await zyraConfirm(\'Apagar publicação\',\'Esta publicação e as suas interações serão apagadas. Queres continuar?\',\'Apagar\',true))return;try{await socialRequest(\'/api/social/posts/delete\',\'POST\',{post_id:id});await loadSocialFeed(true);if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();toast(\'Publicação apagada.\')}catch(e){toast(e.message)}}\nasync function saveSocialPost(id,button){try{const r=await socialRequest(\'/api/social/posts/save\',\'POST\',{post_id:id});button.textContent=r.saved?\'✓ Guardado\':\'☆ Guardar\';button.classList.toggle(\'on\',r.saved);toast(r.saved?\'Publicação guardada.\':\'Removida dos guardados.\')}catch(e){toast(e.message)}}\nasync function reportSocialPost(id){const reason=prompt(\'Por que motivo queres denunciar? (spam, abuso, conteúdo impróprio, outro)\',\'Outro\');if(reason===null)return;try{await socialRequest(\'/api/social/posts/report\',\'POST\',{post_id:id,reason});toast(\'Denúncia enviada para revisão.\')}catch(e){toast(e.message)}}\n\n\nasync function loadFriends(){try{const r=await socialRequest("/api/social/friends");$("friendRequests").className=r.requests.length?"":"empty";$("friendRequests").innerHTML=r.requests.length?r.requests.map(u=>`<div class="rowline"><span style="flex:1"><b>${esc(u.name)}</b><small class="small" style="display:block">Pedido de amizade</small></span><button class="primary" onclick="respondFriend(${u.id},true)">Aceitar</button><button onclick="respondFriend(${u.id},false)">Recusar</button></div>`).join(""):"Não tens pedidos pendentes.";$("friendList").className=r.friends.length?"":"empty";$("friendList").innerHTML=r.friends.length?r.friends.map(u=>`<div class="rowline"><button class="avatar" onclick="viewUserProfile(${u.id})">${u.avatar?`<img src="${u.avatar}" alt="">`:esc((u.name||"Z").slice(0,1))}</button><span style="flex:1;min-width:0"><b>${esc(u.name)}</b><small class="small" style="display:block">${Number(u.mutual_count)||0} amigos em comum</small></span><button onclick="viewUserProfile(${u.id})">Ver perfil</button></div>`).join(""):"Ainda não tens amigos. Descobre pessoas na ZYRA!"}catch(e){toast(e.message)}}\nasync function addStory(){const text=$("storyText").value.trim(),file=$("storyFile").files[0];if(!text&&!file){toast("Escreve algo ou escolhe uma imagem.");return}try{const img=await fileData(file);await publishZYRAStory(text,img,prefs.audience||"friends");data.stories.unshift({text,image:img});persist();renderStories();closeModal("storyModal");$("storyText").value="";$("storyFile").value="";}catch(e){toast(e.message||"Não foi possível publicar a história.")}}\nlet zyraProfileFriends=[];\nasync function openProfileFriends(targetId){\n const id=Number(targetId||currentUser?.id||0);if(!id)return;\n const box=$("profileFriendsList");box.className="empty";box.textContent="A carregar amigos...";$("profileFriendsModal").classList.add("show");$("closeProfileFriends").onclick=()=>closeModal("profileFriendsModal");\n try{const r=await socialRequest("/api/social/friends?user_id="+id);zyraProfileFriends=r.friends||[];$("profileFriendsSubtitle").textContent=zyraProfileFriends.length+" amigos · números de amigos em comum";\n box.className=zyraProfileFriends.length?"":"empty";\n box.innerHTML=zyraProfileFriends.length?zyraProfileFriends.map(f=>`<div class="rowline"><button class="avatar" onclick="viewUserProfile(${f.id})">${f.avatar?`<img src="${f.avatar}" alt="">`:esc((f.name||"Z").slice(0,1))}</button><span style="flex:1;min-width:0"><b>${esc(f.name)}</b><small class="small" style="display:block">${Number(f.mutual_count)||0} amigos em comum</small></span><button onclick="viewUserProfile(${f.id})">Ver perfil</button></div>`).join(""):"Ainda não há amigos para mostrar.";\n }catch(e){box.textContent=e.message}\n}\nasync function createZYRAGroup(){const name=prompt("Nome do grupo");if(!name)return;const description=prompt("Descrição do grupo (opcional)","")||"";const privacy=confirm("OK = grupo público · Cancelar = grupo privado")?"public":"private";try{await socialRequest("/api/social/groups/create","POST",{name,description,privacy});await loadZYRAGroups();toast("Grupo criado.")}catch(e){toast(e.message)}}\nasync function loadZYRAGroups(){const box=$("zyraGroupsList");if(!box)return;try{const r=await socialRequest("/api/social/groups");box.className=r.groups.length?"":"empty";box.innerHTML=r.groups.length?r.groups.map(g=>`<div class="rowline"><span style="flex:1;min-width:0"><b>${esc(g.name)}</b><small class="small" style="display:block">${esc(g.description||"Comunidade ZYRA")} · ${g.members} membros · ${g.privacy==="private"?"Privado":"Público"}</small></span>${g.joined?"Membro":\'<button class=join-group data-id=\'+g.id+\'>Participar</button>\'}</div>`).join(""):"Ainda não existem grupos. Cria o primeiro!";box.querySelectorAll(".join-group").forEach(b=>b.onclick=()=>joinZYRAGroup(Number(b.dataset.id)))}catch(e){box.textContent=e.message}}\nasync function joinZYRAGroup(id){try{await socialRequest("/api/social/groups/join","POST",{group_id:id});await loadZYRAGroups();toast("Agora fazes parte do grupo.")}catch(e){toast(e.message)}}\nasync function openZYRAAdmin(){const box=$("zyraStatsPanel")||$("zyraAdminPanel");box.innerHTML="A carregar painel...";try{const r=await socialRequest("/api/social/admin/dashboard");if($("zyraAdminEntry"))$("zyraAdminEntry").style.display="block";box.innerHTML=`<div class="grid">${Object.entries(r.stats).map(([k,v])=>`<div class="profile-info-chip"><b>${esc(k.replaceAll("_"," ").toUpperCase())}</b><span>${Number(v)}</span></div>`).join("")}</div><h3>Denúncias pendentes</h3>${r.reports.length?r.reports.map(x=>`<div class="rowline"><span style="flex:1"><b>${esc(x.reporter)}</b><small class="small" style="display:block">${esc(x.reason)} · Publicação: ${esc(x.body||"").slice(0,90)}</small></span><button onclick="reviewZYRAReport(${x.id},\'reviewed\')">Rever</button><button onclick="reviewZYRAReport(${x.id},\'dismissed\')">Arquivar</button></div>`).join(""):"<p class=small>Sem denúncias pendentes.</p>"}`}catch(e){box.innerHTML=`<div class="admin-help"><b>Painel profissional protegido</b><p>${esc(e.message)}</p><p>Para ativar as estatísticas, define ZYRA_ADMIN_EMAILS com o e-mail da conta administradora no ambiente onde o servidor Python é iniciado. O painel não fica aberto a utilizadores comuns.</p></div>`;if($("zyraAdminEntry"))$("zyraAdminEntry").style.display="block"}}\nasync function reviewZYRAReport(id,action){try{await socialRequest("/api/social/admin/report","POST",{report_id:id,action});await openZYRAAdmin();toast("Denúncia atualizada.")}catch(e){toast(e.message)}}\nasync function publishZYRAStory(text,media="",audience="friends"){try{await socialRequest("/api/social/stories/create","POST",{text,media,media_type:media?"image":"text",audience});toast("História publicada por 24 horas.");}catch(e){toast(e.message)}}\n\n\nfunction showReplyBox(postId,commentId){const box=$(\'reply-box-\'+commentId);if(box){box.style.display=box.style.display===\'none\'?\'block\':\'none\';if(box.style.display===\'block\')$(\'reply-input-\'+commentId)?.focus()}}\nasync function socialReply(postId,commentId){const input=$(\'reply-input-\'+commentId);const text=input?.value.trim();if(!text)return;try{await socialRequest(\'/api/social/reply\',\'POST\',{post_id:postId,comment_id:commentId,text});await loadSocialFeed();if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();const box=$(\'comments-social-\'+postId);if(box)box.style.display=\'block\';toast(\'Resposta publicada.\');refreshNotificationBadges()}catch(e){toast(e.message)}}\nlet activeCommentPostId=null;let activeCommentCache=[];\nfunction openCreate(){closeModal(\'createModal\');$(\'createChoiceModal\').classList.add(\'show\')}\nfunction openPhotoComposer(){closeModal(\'createChoiceModal\');$(\'createModal\').classList.add(\'show\')}\nfunction openLoopFromCreate(){closeModal(\'createChoiceModal\');const input=$(\'loopFileInput\');if(input)input.click();else toast(\'Abre o teu perfil para carregar um Loop.\')}\nfunction socialPostCard(p){window.zyraLastPosts=window.zyraLastPosts||[];window.zyraLastPosts=window.zyraLastPosts.filter(x=>Number(x.id)!==Number(p.id));window.zyraLastPosts.push(p);\n activeCommentCache=activeCommentCache||[];window.zyraCommentCache=window.zyraCommentCache||{};window.zyraCommentCache[p.id]=p.comments||[];\n const comments=(p.comments||[]).map(c=>`<div class="commentline" data-comment-id="${c.id}" data-likes="${c.likes||0}" data-liked="${c.liked?1:0}" style="${c.parent_comment_id?\'margin-left:18px;border-left:2px solid #7436a0;padding-left:9px\':\'\'}"><b>${esc(c.name)}:</b> ${esc(c.text)}</div>`).join(\'\');\n const image=p.image?`<img class="postimg" src="${p.image}" alt="Imagem da publicação">`:`<div class="postplaceholder">ZYRA · CONNECT TO THE WORLD</div>`;\n const counts=p.reaction_counts||{};const totalReactions=Object.values(counts).reduce((sum,n)=>sum+(Number(n)||0),0);const reactionSummary=SOCIAL_REACTIONS.filter(([emoji])=>(counts[emoji]||0)>0).slice(0,3).map(([emoji])=>`<span>${emoji}</span>`).join(\'\');const selected=SOCIAL_REACTIONS.find(([emoji])=>emoji===p.my_reaction);const likeIcon=selected?selected[0]:\'♡\';const picker=SOCIAL_REACTIONS.map(([emoji,label])=>`<button class="zyra-reaction-choice" title="${label}" aria-label="${label}" onclick="setSocialReaction(${p.id},\'${emoji}\')">${emoji}</button>`).join(\'\');\n return `<article class="post"><div class="posthead"><button class="post-user-link" onclick="viewUserProfile(${p.owner_id})"><div class="avatar">${p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||\'Z\').slice(0,1).toUpperCase())}</div><div class="meta"><b>${esc(p.name)}</b><div class="muted">${esc(p.time)} · 🌐 Público</div></div></button><button class="post-menu-trigger" aria-label="Mais opções da publicação" title="Mais opções" onclick="togglePostMenu(event,${p.id})">⋮</button><div class="post-menu" id="post-menu-${p.id}"><button onclick="saveSocialPost(${p.id},this)">☆ Guardar publicação</button><button onclick="copySocialPostLink(${p.id})">🔗 Copiar ligação</button>${currentUser&&Number(currentUser.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${p.id})">✎ Editar publicação</button><button class="danger" onclick="deleteSocialPost(${p.id})">⌫ Apagar publicação</button>`:`<button onclick="reportSocialPost(${p.id})">⚑ Denunciar publicação</button><button class="danger" onclick="blockSocialPostAuthor(${p.owner_id})">⊘ Bloquear utilizador</button>`}</div></div><p class="posttext">${esc(p.text||\'\')}</p>${image}<div class="zyra-engagement"><div class="zyra-reaction-summary">${reactionSummary}<span class="zyra-engagement-count">${totalReactions||\'\'}</span></div><span>${(p.comments||[]).length?`${p.comments.length} comentários`:\'\'}</span></div><div class="zyra-reaction-picker" id="reaction-picker-${p.id}" style="display:none">${picker}</div><div class="postactions zyra-post-actions"><button class="${selected?\'on\':\'\'}" onclick="setSocialReaction(${p.id},\'❤️\')">${likeIcon}</button><button onclick="openCommentsSheet(${p.id})">▢ Comentar</button><button onclick="sharePost(${p.id})">↗ Partilhar</button><button onclick="toggleSocialReactionPicker(${p.id})">＋ Reações</button></div><div class="comments" id="comments-social-${p.id}" style="display:none">${comments}</div></article>`;\n}\nfunction openCommentsSheet(postId){activeCommentPostId=Number(postId);activeCommentCache=(window.zyraCommentCache||{})[postId]||[];const post=document.querySelector(\'#comments-social-\'+postId)?.closest(\'.post\');const summary=post?.querySelector(\'.zyra-reaction-summary\');$(\'commentSheetReactions\').innerHTML=summary?summary.innerHTML:\'❤️ 😂 😮\';$(\'commentSheetReactionCount\').textContent=post?.querySelector(\'.zyra-engagement-count\')?.textContent||\'0\';renderCommentSheet();$(\'commentSheetBack\').classList.add(\'show\');document.body.style.overflow=\'hidden\'}\nfunction closeCommentSheet(){$(\'commentSheetBack\').classList.remove(\'show\');document.body.style.overflow=\'\';activeCommentPostId=null}\nfunction renderCommentSheet(){const list=$(\'commentSheetList\');list.innerHTML=activeCommentCache.length?activeCommentCache.map(c=>`<div class="zyra-comment ${c.parent_comment_id?\'reply\':\'\'}"><div class="zyra-comment-avatar">${esc((c.name||\'Z\').slice(0,1).toUpperCase())}</div><div style="min-width:0;flex:1"><div class="zyra-comment-bubble"><b>${esc(c.name)}</b><p>${esc(c.text)}</p></div><div class="zyra-comment-actions"><button class="${c.liked?\'liked\':\'\'}" onclick="likeSheetComment(${c.id},this)">Curtir · ${c.likes||0}</button><button onclick="replyInSheet(${c.id},${JSON.stringify(c.name||\'membro\')})">Responder</button></div></div></div>`).join(\'\'):\'<div class="empty">Ainda não há comentários. Sê a primeira pessoa a comentar!</div>\';list.scrollTop=list.scrollHeight}\nasync function refreshSheetComments(){const id=activeCommentPostId;await loadSocialFeed();if($(\'profile\')?.classList.contains(\'active\'))await renderProfile();activeCommentCache=(window.zyraCommentCache||{})[id]||[];activeCommentPostId=id;renderCommentSheet()}\nasync function sendSheetComment(){const input=$(\'commentSheetInput\'),text=input.value.trim();if(!activeCommentPostId||!text)return;const id=activeCommentPostId;input.disabled=true;try{const replyTo=Number(input.dataset.replyTo||0);if(replyTo)await socialRequest(\'/api/social/reply\',\'POST\',{post_id:id,comment_id:replyTo,text});else await socialRequest(\'/api/social/comment\',\'POST\',{post_id:id,text});input.value=\'\';input.dataset.replyTo=\'\';input.placeholder=\'Comente...\';await refreshSheetComments();toast(replyTo?\'Resposta publicada.\':\'Comentário publicado.\');refreshNotificationBadges()}catch(e){toast(e.message)}finally{input.disabled=false;input.focus()}}\nfunction replyInSheet(commentId,name){const input=$(\'commentSheetInput\');input.dataset.replyTo=String(commentId);input.placeholder=\'Responder a \'+name+\'...\';input.focus()}\nasync function likeSheetComment(commentId,button){try{const r=await socialRequest(\'/api/social/comment-like\',\'POST\',{comment_id:commentId});button.classList.toggle(\'liked\',r.liked);button.textContent=\'Curtir · \'+r.likes;const c=activeCommentCache.find(x=>x.id===commentId);if(c){c.liked=r.liked;c.likes=r.likes}}catch(e){toast(e.message)}}\nfunction chooseCommentImage(){toast(\'O envio de fotografias nos comentários será adicionado numa próxima etapa.\');}\nfunction insertCommentToken(token){const input=$(\'commentSheetInput\'),start=input.selectionStart||input.value.length;input.value=input.value.slice(0,start)+token+input.value.slice(start);input.focus();input.setSelectionRange(start+token.length,start+token.length)}\n\nfunction togglePostMenu(ev,id){ev?.stopPropagation();document.querySelectorAll(\'.post-menu.open\').forEach(m=>{if(m.id!==\'post-menu-\'+id)m.classList.remove(\'open\')});const menu=$(\'post-menu-\'+id);if(menu)menu.classList.toggle(\'open\')}\ndocument.addEventListener(\'click\',ev=>{if(!ev.target.closest(\'.post-menu\')&&!ev.target.closest(\'.post-menu-trigger\'))document.querySelectorAll(\'.post-menu.open\').forEach(m=>m.classList.remove(\'open\'))});\nasync function copySocialPostLink(id){const url=location.origin+\'/#post-\'+id;try{if(navigator.clipboard?.writeText)await navigator.clipboard.writeText(url);else{const t=document.createElement(\'textarea\');t.value=url;document.body.appendChild(t);t.select();document.execCommand(\'copy\');t.remove()}toast(\'Ligação copiada.\')}catch(e){toast(\'Não foi possível copiar a ligação neste navegador.\')}}\nasync function blockSocialPostAuthor(userId){if(!await zyraConfirm(\'Bloquear utilizador\',\'Queres bloquear este utilizador? Deixarás de ver as suas publicações.\',\'Bloquear\',true))return;try{await socialRequest(\'/api/social/block\',\'POST\',{user_id:userId});document.querySelectorAll(\'.post-menu.open\').forEach(m=>m.classList.remove(\'open\'));await loadSocialFeed();toast(\'Utilizador bloqueado.\')}catch(e){toast(e.message)}}\n\n</script><div class="modalback" id="createChoiceModal" onclick="if(event.target===this)closeModal(\'createChoiceModal\')"><div class="modal"><h2>Criar na ZYRA</h2><p class="small">O que queres partilhar hoje?</p><div class="create-choice-grid"><button class="create-choice" onclick="openPhotoComposer()"><span>📷</span><b>Foto / publicação</b><small>Partilha uma imagem e uma mensagem</small></button><button class="create-choice" onclick="openLoopFromCreate()"><span>▶️</span><b>Loop / vídeo</b><small>Publica um vídeo curto</small></button></div><div class="modalactions"><button onclick="closeModal(\'createChoiceModal\')">Cancelar</button></div></div></div>\n<div class="modalback" id="profileFriendsModal"><div class="modal"><h2>Amigos</h2><p class="small" id="profileFriendsSubtitle">Amigos e amigos em comum</p><div id="profileFriendsList" class="empty">A carregar...</div><div class="modalactions"><button id="closeProfileFriends">Fechar</button></div></div></div><div class="comment-sheet-back" id="commentSheetBack" onclick="if(event.target===this)closeCommentSheet()"><section class="comment-sheet" role="dialog" aria-modal="true" aria-label="Comentários"><div class="comment-sheet-handle"></div><div class="comment-sheet-summary"><span class="reaction-bubbles" id="commentSheetReactions">❤️ 😂 😮</span><span id="commentSheetReactionCount">0</span><span class="comment-sheet-title">Comentários</span><button onclick="closeCommentSheet()" style="background:none;border:0;font-size:22px">×</button></div><div class="comment-sheet-list" id="commentSheetList"></div><div class="comment-sheet-compose"><div class="comment-compose-tools"><button onclick="chooseCommentImage()">▧ Foto</button><button onclick="insertCommentToken(\'GIF \')">GIF</button><button onclick="insertCommentToken(\'@\')">@ Menção</button><button onclick="insertCommentToken(\' 😊\')">☺ Emoji</button><input id="commentImageInput" type="file" accept="image/*" hidden></div><div class="comment-compose-row"><input id="commentSheetInput" placeholder="Comente..." maxlength="1000" onkeydown="if(event.key===\'Enter\')sendSheetComment()"><button class="comment-send" onclick="sendSheetComment()">➤</button></div></div></section></div><script>\nasync function loadZYRAMarket(){const box=$(\'marketListings\');if(!box)return;try{const r=await socialRequest(\'/api/social/market\');box.className=r.listings.length?\'module-card\':\'empty\';box.innerHTML=r.listings.length?r.listings.map(x=>`<article class="module-item" data-search="${esc((x.title+\' \'+x.description+\' \'+x.category).toLowerCase())}">${x.image_data?`<img class="module-thumb" src="${x.image_data}">`:`<div class="module-thumb"></div>`}<div class="module-meta"><b>${esc(x.title)}</b><small>${esc(x.category)} · ${Number(x.price).toLocaleString(\'pt-PT\')} ${esc(x.currency)} · ${esc(x.seller)}</small><small>${esc(x.description||\'Sem descrição\')}</small><div class="module-actions">${Number(x.seller_id)===Number(currentUser.id)?`<button onclick="removeMarketListing(${x.id})">Remover anúncio</button>`:`<button class="primary" onclick="contactMarketSeller(${x.id},${jsString(x.title)})">Contactar vendedor</button>`}</div></div></article>`).join(\'\'):\'Ainda não existem anúncios. Sê o primeiro a publicar!\'}catch(e){box.textContent=e.message}}\nfunction openMarketCreate(){const title=prompt(\'Nome do produto ou serviço\');if(!title)return;const price=prompt(\'Preço em AOA\',\'0\');if(price===null)return;const description=prompt(\'Descrição\',\'\')||\'\';const category=prompt(\'Categoria\',\'Outros\')||\'Outros\';createMarketListing(title,price,description,category)}\nasync function createMarketListing(title,price,description,category){try{await socialRequest(\'/api/social/market/create\',\'POST\',{title,price,description,category,currency:\'AOA\'});await loadZYRAMarket();toast(\'Anúncio publicado.\')}catch(e){toast(e.message)}}\nasync function removeMarketListing(id){if(!confirm(\'Remover este anúncio?\'))return;try{await socialRequest(\'/api/social/market/delete\',\'POST\',{listing_id:id});await loadZYRAMarket()}catch(e){toast(e.message)}}\nasync function contactMarketSeller(id,title){const text=prompt(\'Mensagem ao vendedor sobre: \'+title);if(!text)return;try{await socialRequest(\'/api/social/market/contact\',\'POST\',{listing_id:id,text});toast(\'Mensagem enviada ao vendedor.\')}catch(e){toast(e.message)}}\nasync function loadZYRAEvents(){const box=$(\'zyraEventsList\');if(!box)return;try{const r=await socialRequest(\'/api/social/events\');box.className=r.events.length?\'module-card\':\'empty\';box.innerHTML=r.events.length?r.events.map(e=>`<article class="module-item"><div class="module-thumb" style="display:grid;place-items:center;font-size:28px">📅</div><div class="module-meta"><b>${esc(e.title)}</b><small>🗓 ${esc(e.starts_at.replace(\'T\',\' \'))} · 📍 ${esc(e.location||\'Local a anunciar\')}</small><small>${esc(e.owner)} · ${e.attendees} participantes</small><small>${esc(e.description||\'\')}</small><div class="module-actions">${e.my_status===\'going\'?`<button onclick="rsvpZYRAEvent(${e.id},\'cancelled\')">✓ Participação confirmada · Cancelar</button>`:`<button class="primary" onclick="rsvpZYRAEvent(${e.id},\'going\')">Participar</button>`}<button onclick="rsvpZYRAEvent(${e.id},\'interested\')">Tenho interesse</button></div></div></article>`).join(\'\'):\'Ainda não há eventos. Cria o primeiro!\'}catch(e){box.textContent=e.message}}\nfunction openEventCreate(){const title=prompt(\'Nome do evento\');if(!title)return;const starts_at=prompt(\'Data e hora (AAAA-MM-DDTHH:MM)\',\'2026-12-20T18:00\');if(!starts_at)return;const location=prompt(\'Local\',\'Luanda\')||\'\';const description=prompt(\'Descrição\',\'\')||\'\';createZYRAEvent(title,starts_at,location,description)}\nasync function createZYRAEvent(title,starts_at,location,description){try{await socialRequest(\'/api/social/events/create\',\'POST\',{title,starts_at,location,description});await loadZYRAEvents();toast(\'Evento criado.\')}catch(e){toast(e.message)}}\nasync function rsvpZYRAEvent(id,status){try{await socialRequest(\'/api/social/events/rsvp\',\'POST\',{event_id:id,status});await loadZYRAEvents();toast(\'Resposta registada.\')}catch(e){toast(e.message)}}\nfunction filterModuleCards(id,q){const root=$(id);if(root)root.querySelectorAll(\'[data-search]\').forEach(el=>el.style.display=el.dataset.search.includes(q.toLowerCase())?\'\':\'none\')}\nasync function openZYRAGroup(id){const box=$(\'zyraGroupDetail\');box.style.display=\'block\';box.innerHTML=\'A carregar comunidade...\';try{const r=await socialRequest(\'/api/social/groups/detail?id=\'+id);const g=r.group;box.innerHTML=`<h3>${esc(g.name)}</h3><p class="small">${esc(g.description)} · ${g.members} membros</p>${g.joined?`<textarea id="groupPostText" class="field" placeholder="Partilha com o grupo"></textarea><button class="primary" onclick="publishGroupPost(${g.id})">Publicar no grupo</button>`:\'<p class="small">Participa para publicar.</p>\'}<h3>Publicações</h3>${r.posts.map(p=>`<div class="rowline"><div><b>${esc(p.name)}</b><p>${esc(p.body)}</p></div></div>`).join(\'\')||\'<div class="empty">Ainda não há publicações.</div>\'}<h3>💬 Conversa do grupo</h3><div class="module-card">${r.messages.slice().reverse().map(m=>`<div class="rowline"><div><b>${esc(m.name)}</b><p>${esc(m.body)}</p></div></div>`).join(\'\')||\'<p class="small">Ainda não há mensagens. Começa a conversa!</p>\'}${g.joined?`<textarea id="groupMessageText" class="field" placeholder="Escreve para todos os membros..."></textarea><button class="primary" onclick="sendGroupMessage(${g.id})">Enviar mensagem</button>`:\'\'}</div>`;box.scrollIntoView({behavior:\'smooth\'})}catch(e){box.textContent=e.message}}\nasync function publishGroupPost(id){const text=$(\'groupPostText\').value.trim();if(!text)return;try{await socialRequest(\'/api/social/groups/post\',\'POST\',{group_id:id,text});await openZYRAGroup(id);toast(\'Publicação adicionada.\')}catch(e){toast(e.message)}}\nasync function sendGroupMessage(id){const el=$(\'groupMessageText\');const text=el?.value.trim();if(!text)return;try{await socialRequest(\'/api/social/groups/message\',\'POST\',{group_id:id,text});await openZYRAGroup(id);toast(\'Mensagem enviada ao grupo.\')}catch(e){toast(e.message)}}\nloadZYRAGroups=async function(){const box=$(\'zyraGroupsList\');if(!box)return;try{const r=await socialRequest(\'/api/social/groups\');window.zyraGroupCache=r.groups||[];box.className=r.groups.length?\'\':\'empty\';box.innerHTML=r.groups.length?r.groups.map(g=>`<div class="rowline"><span style="flex:1;min-width:0"><b>${esc(g.name)}</b><small class="small" style="display:block">${esc(g.description||\'Comunidade ZYRA\')} · ${g.members} membros · ${g.privacy===\'private\'?\'Privado\':\'Público\'}</small></span><button onclick="openZYRAGroup(${g.id})">Abrir</button>${g.joined?\'Membro\':`<button onclick="joinZYRAGroup(${g.id})">Participar</button>`}</div>`).join(\'\'):\'Ainda não existem grupos. Cria o primeiro!\'}catch(e){box.textContent=e.message}};\nconst _searchAll515=searchAll;searchAll=async function(){const q=$(\'searchInput\').value.trim();if(!q){$(\'searchResults\').textContent=\'Pesquisa pessoas, grupos, produtos e eventos.\';return}try{const r=await socialRequest(\'/api/social/discover?q=\'+encodeURIComponent(q));const sec=(t,a,fn)=>a.length?`<h3>${t}</h3>${a.map(fn).join(\'\')}`:\'\';const html=sec(\'👥 Pessoas\',r.users,u=>`<div class="rowline"><b style="flex:1">${esc(u.name)}</b><button onclick="viewUserProfile(${u.id})">Ver perfil</button></div>`)+sec(\'👥 Grupos\',r.groups,g=>`<div class="rowline"><b style="flex:1">${esc(g.name)}</b><button onclick="openZYRAGroup(${g.id})">Abrir</button></div>`)+sec(\'🛍️ Produtos\',r.products,x=>`<div class="rowline"><b style="flex:1">${esc(x.title)}</b><small>${Number(x.price).toLocaleString(\'pt-PT\')} ${esc(x.currency)}</small></div>`)+sec(\'📅 Eventos\',r.events,e=>`<div class="rowline"><b style="flex:1">${esc(e.title)}</b><small>${esc(e.location)}</small></div>`)+sec(\'📰 Publicações\',r.posts,p=>`<div class="rowline"><span style="flex:1"><b>${esc(p.name)}</b><small class="small">${esc(p.body)}</small></span></div>`);$(\'searchResults\').innerHTML=html||\'Nenhum resultado encontrado.\'}catch(e){$(\'searchResults\').textContent=e.message}};\nconst zyraGoOriginal=window.go;if(typeof zyraGoOriginal===\'function\'){window.go=function(screen){zyraGoOriginal(screen);if(screen===\'market\')loadZYRAMarket();if(screen===\'events\')loadZYRAEvents();if(screen===\'groups\')loadZYRAGroups()}};\n</script><style>\n.composer-expanded{align-items:flex-start;padding:11px;border-radius:22px}.composer-main{flex:1;min-width:0}.composer-expanded #quickPostText{width:100%;min-width:0;border:1px solid #68407d;border-radius:22px;background:#21152d;color:#fff;padding:13px 15px;font-size:14px;outline:none}.composer-expanded #quickPostText:focus{border-color:#d64bff;box-shadow:0 0 0 2px #a52cff33}.composer-tools{display:flex;align-items:center;gap:7px;margin-top:9px;flex-wrap:wrap}.composer-tool{border:1px solid #57316f;border-radius:18px;padding:7px 12px;background:#291936;color:#e7d6f4;font-size:12px}.composer-publish{margin-left:auto;border:0;border-radius:18px;padding:8px 17px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:800;font-size:12px}.chat-notes-heading{display:flex;align-items:baseline;justify-content:space-between;padding:8px 4px 5px}.chat-notes-heading small{color:#bdaaca;font-size:11px}.chat-notes-rail{display:flex;gap:14px;overflow-x:auto;padding:9px 2px 17px;scrollbar-width:none}.chat-notes-rail::-webkit-scrollbar{display:none}.note-person{flex:0 0 68px;width:68px;border:0;background:none;color:#f7efff;display:flex;flex-direction:column;align-items:center;gap:6px;padding:0}.note-person b{font-size:11px;max-width:68px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.note-avatar-wrap{width:62px;height:62px;position:relative;border-radius:50%;padding:3px;background:linear-gradient(135deg,#8b20ff,#ed35c7);box-shadow:0 0 12px #a52cff55}.note-avatar{width:100%;height:100%;border-radius:50%;display:grid;place-items:center;overflow:hidden;background:#2a1937;font-size:22px;font-weight:800;border:2px solid #100817}.note-avatar img{width:100%;height:100%;object-fit:cover}.note-avatar-wrap i{position:absolute;right:-2px;bottom:-1px;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;background:#ed35c7;border:2px solid #08040e;font-style:normal;font-weight:900}.note-bubble{position:absolute;top:-8px;left:50%;transform:translateX(-50%);max-width:100px;padding:4px 7px;border-radius:10px;background:#352044;border:1px solid #9b50bf;font-size:9px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;z-index:2}\n\n/* V5.16: identidade visual e menus contextuais */\n.tabs .tab{color:#f5eaff!important;background:transparent!important;border:0!important;border-bottom:3px solid transparent!important;border-radius:0!important;box-shadow:none!important}\n.tabs .tab.active{color:#df72ff!important;border-bottom-color:#ed35c7!important;text-shadow:0 0 12px #d02cff!important}\n.tabs .tab.active:after{content:none!important}\n.posthead{position:relative}\n.post-menu-trigger{margin-left:auto;flex:0 0 38px;width:38px;height:38px;border:1px solid #58316f;border-radius:50%;background:#281638;color:#f2dfff;font-size:22px;line-height:1}\n.post-menu{display:none;position:absolute;right:10px;top:54px;z-index:8;width:min(245px,75vw);padding:7px;background:#21132f;border:1px solid #8a3ab1;border-radius:16px;box-shadow:0 12px 32px #000b}\n.post-menu.open{display:block}\n.post-menu button{display:flex;width:100%;align-items:center;gap:10px;padding:12px 10px;border:0;border-radius:10px;background:transparent;color:#f6eaff;text-align:left;font-size:13px}\n.post-menu button:active,.post-menu button:hover{background:#48205f}\n.post-menu button.danger{color:#ff91ac}\n.admin-help{padding:13px;border:1px solid #70418b;border-radius:14px;background:#21132f;color:#ead9f6;line-height:1.5}\n.admin-stat{min-height:90px;display:flex;flex-direction:column;justify-content:space-between}\n.admin-stat strong{font-size:26px;color:#e7a0ff}\n\n/* V5.18 — acabamento do compositor, navegação e ações do feed */\n.create-choice-grid{grid-template-columns:repeat(2,minmax(0,1fr))}\n\n.zyra-post-actions{display:flex!important;visibility:visible!important;opacity:1!important;min-height:48px;gap:4px}\n.zyra-post-actions button{display:flex!important;align-items:center;justify-content:center;gap:5px;min-width:0;padding:8px 4px;font-size:12px}\n.zyra-post-actions button .zyra-action-icon{font-size:17px}\n.post-user-link{display:flex;align-items:center;gap:10px;flex:1;min-width:0;padding:0;border:0;background:transparent;color:inherit;text-align:left}\n.post-user-link .avatar{flex:0 0 45px}\n.post-menu-trigger{margin-left:auto;flex:0 0 38px;width:38px;height:38px;border:1px solid #58316f;border-radius:50%;background:#281638;color:#f2dfff;font-size:22px}\n.post-menu{display:none;position:absolute;right:10px;top:54px;z-index:15;width:min(245px,75vw);padding:7px;background:#21132f;border:1px solid #8a3ab1;border-radius:16px;box-shadow:0 12px 32px #000b}\n.post-menu.open{display:block}\n.post-menu button{display:flex;width:100%;align-items:center;gap:10px;padding:12px 10px;border:0;border-radius:10px;background:transparent;color:#f6eaff;text-align:left;font-size:13px}\n.post-menu button.danger{color:#ff91ac}\n.posthead{position:relative}\n.chat-notes-rail{min-height:115px}\n.note-person{cursor:pointer}\n.tab,.navbtn{touch-action:manipulation}\n</style><script>\nasync function quickTextPost(){const input=$(\'quickPostText\');const text=(input?.value||\'\').trim();if(!text){toast(\'Escreve o teu texto antes de publicar.\');input?.focus();return}try{await socialRequest(\'/api/social/posts\',\'POST\',{text,image:\'\'});input.value=\'\';await loadSocialFeed(true);toast(\'Publicação de texto partilhada!\')}catch(e){toast(e.message)}}\nfunction chatNoteKey(){return \'zyra_chat_note_\'+String(currentUser?.id||\'guest\')}\nfunction editMyChatNote(){const old=localStorage.getItem(chatNoteKey())||\'\';const note=prompt(\'Escreve uma nota curta para os teus amigos (até 60 caracteres):\',old);if(note===null)return;const clean=note.trim().slice(0,60);if(clean)localStorage.setItem(chatNoteKey(),clean);else localStorage.removeItem(chatNoteKey());renderChatNotes(window.zyraChatsCache||[])}\nfunction renderChatNotes(chats){const rail=$(\'chatNotesRail\');if(!rail)return;const own=localStorage.getItem(chatNoteKey())||\'\';const avatar=currentUser?.avatar||\'\';const ownFace=avatar?`<img src="${avatar}" alt="">`:esc((currentUser?.name||\'Z\').slice(0,1).toUpperCase());rail.innerHTML=`<button class="note-person own-note" onclick="editMyChatNote()"><span class="note-avatar-wrap"><span class="note-avatar">${ownFace}</span><i>＋</i>${own?`<span class="note-bubble">${esc(own)}</span>`:\'\'}</span><b>A tua nota</b></button>`+(chats||[]).filter(c=>c.avatar||c.name).slice(0,20).map(c=>`<button class="note-person friend-note" onclick="openChat(${Number(c.id)},${jsString(c.name||\'Conversa\')})"><span class="note-avatar-wrap"><span class="note-avatar">${c.avatar?`<img src="${c.avatar}" alt="">`:esc((c.name||\'Z\').slice(0,1).toUpperCase())}</span></span><b>${esc(c.name||\'Amigo\')}</b></button>`).join(\'\')}\nloadChats=async function(){try{const r=await socialRequest(\'/api/social/chats\');window.zyraChatsCache=r.chats||[];renderChatNotes(window.zyraChatsCache);$(\'chatList\').innerHTML=window.zyraChatsCache.length?window.zyraChatsCache.map(c=>`<button class="chatRow" onclick="openChat(${Number(c.id)},${jsString(c.name||\'Conversa\')})"><span class="avatar ${c.online?\'is-online\':\'\'}">${c.avatar?`<img class="chatAvatarPhoto" src="${c.avatar}" alt="">`:esc((c.name||\'Z\').slice(0,1).toUpperCase())}</span><span class="chatRow-main"><span class="chatRow-name"><b>${esc(c.name||\'Utilizador\')}</b><small class="chatRow-time">${esc(c.time_label||\'\')}</small></span><span class="chatRow-preview">${esc(c.last_message||\'Nova conversa\')}</span></span><span class="chatRow-end">${c.unread?`<span class="chat-unread">${Number(c.unread)}</span>`:\'\'}</span></button>`).join(\'\'):\'<div class="empty">Ainda não tens conversas. Encontra amigos para começar a conversar.</div>\'}catch(e){$(\'chatList\').innerHTML=`<div class="empty">${esc(e.message)}</div>`;renderChatNotes([])}};\n</script>\n<script>\n/* Criar: mantém o painel de opções da referência V5.14 e inclui publicação só de texto. */\nfunction openCreate(){\n  const old=$(\'createModal\');if(old)old.classList.remove(\'show\');\n  const choice=$(\'createChoiceModal\');if(choice)choice.classList.add(\'show\');\n}\nfunction openPhotoComposer(){\n  $(\'createChoiceModal\')?.classList.remove(\'show\');\n  $(\'createModal\')?.classList.add(\'show\');\n  setTimeout(()=>$(\'postText\')?.focus(),120);\n}\n\n\n/* Navegação: garante que o separador Conversas abre sempre a caixa de entrada. */\nconst zyraGoV518 = window.go;\nwindow.go = function(id,el){\n  document.querySelectorAll(\'.screen\').forEach(screen=>screen.classList.toggle(\'active\',screen.id===id));\n  document.querySelectorAll(\'.tab,.navbtn,.zyraMini\').forEach(btn=>{\n    const target=btn.dataset.screen || ((btn.getAttribute(\'onclick\')||\'\').match(/go\\([\'"]([^\'"]+)/)||[])[1];\n    btn.classList.toggle(\'active\',target===id);\n  });\n  if(el && !el.dataset.screen)el.classList.add(\'active\');\n  window.scrollTo({top:0,behavior:\'smooth\'});\n  if(id===\'messages\'){\n    const list=$(\'chatList\'),thread=$(\'chatThread\');\n    if(!activeChatId){\n      if(thread)thread.style.display=\'none\';\n      if(list)list.style.display=\'block\';\n      loadChats();\n    }else{\n      if(thread && thread.style.display===\'none\' && list)list.style.display=\'block\';\n    }\n  }\n  if(id===\'profile\')renderProfile();\n  if(id===\'publicProfile\' && window.zyraViewedProfileId) { /* perfil público já carregado */ }\n  if(id===\'saved\')renderSaved();\n  if(id===\'friends\')loadFriends();\n  if(id===\'home\')loadSocialFeed();\n  if(id===\'alerts\')loadNotifications();\n  if(id===\'stats\')openZYRAAdmin();\n  if(id===\'groups\')loadZYRAGroups();\n  if(id===\'market\')loadZYRAMarket?.();\n  if(id===\'events\')loadZYRAEvents?.();\n};\n\n/* Um toque na própria fotografia abre o próprio perfil, não o perfil público. */\nconst zyraViewUserProfileV518 = window.viewUserProfile;\nwindow.viewUserProfile = async function(id){\n  const target=Number(id||0),own=Number(currentUser?.id||0);\n  if(target && own && target===own){go(\'profile\');return;}\n  window.zyraViewedProfileId=target;\n  if(typeof zyraViewUserProfileV518===\'function\')return await zyraViewUserProfileV518(target);\n};\n\n/* Fotos das notas abrem o perfil do amigo; a nota própria abre o perfil e o + edita a nota. */\nconst zyraRenderChatNotesV518 = window.renderChatNotes;\nwindow.renderChatNotes = function(chats){\n  const rail=$(\'chatNotesRail\');if(!rail)return;\n  const own=localStorage.getItem(chatNoteKey())||\'\';\n  const avatar=data.avatar||currentUser?.avatar||\'\';\n  const ownFace=avatar?`<img src="${avatar}" alt="">`:esc((currentUser?.name||\'Z\').slice(0,1).toUpperCase());\n  rail.innerHTML=`<button class="note-person own-note" onclick="go(\'profile\')"><span class="note-avatar-wrap"><span class="note-avatar">${ownFace}</span><i onclick="event.stopPropagation();editMyChatNote()">＋</i>${own?`<span class="note-bubble">${esc(own)}</span>`:\'\'}</span><b>A tua nota</b></button>`+\n    (chats||[]).filter(c=>c.name).slice(0,20).map(c=>`<button class="note-person friend-note" onclick="viewUserProfile(${Number(c.id)})"><span class="note-avatar-wrap"><span class="note-avatar">${c.avatar?`<img src="${c.avatar}" alt="">`:esc((c.name||\'Z\').slice(0,1).toUpperCase())}</span></span><b>${esc(c.name||\'Amigo\')}</b></button>`).join(\'\');\n};\n\n/* Recupera os botões de interação e o menu ⋮ em cada publicação, também no perfil. */\nconst zyraSocialPostCardV518 = window.socialPostCard;\nwindow.socialPostCard = function(p){\n  let html=zyraSocialPostCardV518(p);\n  const menu=`<button class="post-menu-trigger" aria-label="Mais opções da publicação" title="Mais opções" onclick="togglePostMenu(event,${Number(p.id)})">⋮</button><div class="post-menu" id="post-menu-${Number(p.id)}"><button onclick="saveSocialPost(${Number(p.id)},this)">☆ Guardar publicação</button><button onclick="copySocialPostLink(${Number(p.id)})">🔗 Copiar ligação</button>${Number(currentUser?.id)===Number(p.owner_id)?`<button onclick="editSocialPost(${Number(p.id)})">✎ Editar publicação</button><button class="danger" onclick="deleteSocialPost(${Number(p.id)})">⌫ Apagar publicação</button>`:`<button onclick="reportSocialPost(${Number(p.id)})">⚑ Denunciar publicação</button><button class="danger" onclick="blockSocialPostAuthor(${Number(p.owner_id)})">⊘ Bloquear utilizador</button>`}</div>`;\n  if(!html.includes(\'post-menu-trigger\')){\n    html=html.replace(\'</button></div><p class="posttext">\',\'</button>\'+menu+\'</div><p class="posttext">\');\n  }\n  html=html.replace(\'>▢ Comentar</button>\',\'><span class="zyra-action-icon">💬</span>Comentar</button>\');\n  html=html.replace(\'>↗ Partilhar</button>\',\'><span class="zyra-action-icon">↗</span>Partilhar</button>\');\n  html=html.replace(\'>＋ Reações</button>\',\'><span class="zyra-action-icon">😊</span>Reações</button>\');\n  html=html.replace(\'<div class="post-owner-tools">\',\'<div class="post-owner-tools" style="display:none">\');\n  return html;\n};\n\n/* Evita que o toque no avatar seja interceptado por botões vizinhos do cartão. */\ndocument.addEventListener(\'click\',ev=>{\n  const avatarLink=ev.target.closest(\'.post-user-link\');\n  if(avatarLink)ev.stopPropagation();\n});\n</script>\n\n<script>\n/* V5.22 — reações por pressão longa e guardar sem perder o ícone SVG. */\nlet zyra522HoldTimer=null,zyra522HoldOpened=false;\nfunction startZYRAReactionHold(postId){\n  zyra522HoldOpened=false;\n  if(zyra522HoldTimer)clearTimeout(zyra522HoldTimer);\n  zyra522HoldTimer=setTimeout(()=>{zyra522HoldOpened=true;toggleSocialReactionPicker(postId)},480);\n}\nfunction cancelZYRAReactionHold(){if(zyra522HoldTimer){clearTimeout(zyra522HoldTimer);zyra522HoldTimer=null}}\nfunction handleZYRAHeartClick(ev,postId){\n  if(zyra522HoldOpened){zyra522HoldOpened=false;ev.preventDefault();ev.stopPropagation();return}\n  setSocialReaction(postId,\'❤️\');\n}\nasync function toggleSocialSaved(postId,button){\n  try{\n    const result=await socialRequest(\'/api/social/posts/save\',\'POST\',{post_id:postId});\n    button.classList.toggle(\'on\',!!result.saved);\n    button.title=result.saved?\'Remover dos guardados\':\'Guardar publicação\';\n    button.setAttribute(\'aria-label\',button.title);\n    const label=button.querySelector(\'.zyra-action-label\');if(label)label.textContent=result.saved?\'Guardado\':\'Guardar\';\n    toast(result.saved?\'Publicação guardada.\':\'Publicação removida dos guardados.\');\n  }catch(error){toast(error.message||\'Não foi possível guardar a publicação.\')}\n}\n</script>\n</body></html>'

# V5.23.11 — sugestões de pessoas com privacidade equilibrada; sem alterações à base de dados.
HTML = HTML.replace('<title>ZYRA — V5.23.10</title>', '<title>ZYRA — V5.23.12</title>', 1)
HTML = HTML.replace('<title>ZYRA — V5.23.7</title>', '<title>ZYRA — V5.23.12</title>', 1)
HTML = HTML.replace('<div class="card"><b>Pedidos recebidos</b>', '<div class="card"><b>Pessoas que talvez conheças</b><p class="small">Sugestões com base em amigos em comum. A tua privacidade continua a ser respeitada.</p><div id="suggestedPeople" class="empty">A carregar sugestões...</div></div><div class="card"><b>Pedidos recebidos</b>', 1)
HTML = HTML.replace('</body></html>', r"""<script>
async function loadSuggestedPeople(){
  const box=$("suggestedPeople"); if(!box)return;
  try{
    const r=await socialRequest("/api/social/suggestions"); const users=r.users||[];
    box.className=users.length?"":"empty";
    box.innerHTML=users.length?users.map(u=>`<div class="rowline"><button class="people-result-avatar" onclick="viewUserProfile(${Number(u.id)})" aria-label="Abrir perfil">${u.avatar?`<img src="${u.avatar}" alt="">`:esc((u.name||"Z").slice(0,1).toUpperCase())}</button><span style="flex:1;min-width:0"><button class="nameLink" onclick="viewUserProfile(${Number(u.id)})">${esc(u.name||"Utilizador")}</button><small class="small" style="display:block">${Number(u.mutual_count)||0} amigos em comum</small></span><button class="primary" onclick="sendFriendRequest(${Number(u.id)})">Adicionar</button></div>`).join(""):"Não há sugestões novas neste momento. Pesquisa pessoas pelo nome para descobrir mais perfis.";
  }catch(e){box.className="empty";box.textContent="Não foi possível carregar sugestões agora.";}
}
const zyraLoadFriendsV52311=window.loadFriends;
window.loadFriends=async function(){if(typeof zyraLoadFriendsV52311==="function")await zyraLoadFriendsV52311();await loadSuggestedPeople();};
</script>
<style id="zyra-profile-icons-loops-v52321">
.zyra-profile-info-row{display:flex;align-items:center;gap:15px;min-height:43px}
.zyra-info-icon{display:inline-flex!important;align-items:center;justify-content:center;flex:0 0 34px;width:34px;height:34px;color:#d34bff!important}
.zyra-info-icon svg{display:block;width:29px;height:29px;fill:none;stroke:currentColor;stroke-width:2.15;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 4px #b52aff55)}
.zyra-profile-symbol{display:inline-flex!important;align-items:center;justify-content:center;width:31px;height:31px;color:#d52bff!important}
.zyra-profile-symbol svg{width:29px;height:29px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.zyra-profile-tabs button,.public-profile-tabs button{font-weight:650!important;letter-spacing:.1px}
.zyra-profile-tabs button.active,.public-profile-tabs button.active{box-shadow:0 3px 12px #9b19ef30!important}
.zyra-profile-info-card h3{display:flex;align-items:center;gap:9px}
.zyra-profile-info-card{padding:17px 16px!important}
@media(max-width:390px){.zyra-info-icon{flex-basis:31px;width:31px}.zyra-info-icon svg{width:27px;height:27px}}
</style>

</body></html>""", 1)

class ZYRAHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload, cookie=None, clear_cookie=False):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if cookie:
            self.send_header("Set-Cookie", "zyra_session=" + cookie + "; HttpOnly; SameSite=Strict; Path=/; Max-Age=2592000")
        elif clear_cookie:
            self.send_header("Set-Cookie", "zyra_session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > MAX_BODY:
            raise ValueError("Tamanho do pedido inválido.")
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def current_user(self):
        cookie_header = self.headers.get("Cookie", "")
        cookies = {}
        for part in cookie_header.split(";"):
            if "=" in part:
                key, value = part.strip().split("=", 1)
                cookies[key] = value
        return get_user_for_token(cookies.get("zyra_session"))

    def social_user(self):
        user = self.current_user()
        if not user:
            self.send_json(401, {"error": "Inicia sessão para continuar."})
            return None
        return user

    def social_feed(self, user_id, limit=30, offset=0, saved_only=False):
        with connect_db() as db:
            rows = db.execute("""SELECT p.id,p.user_id,p.body,p.image,p.created_at,u.name,
                (SELECT COUNT(*) FROM social_likes l WHERE l.post_id=p.id) AS likes,
                (SELECT l.reaction FROM social_likes l WHERE l.post_id=p.id AND l.user_id=?) AS my_reaction,
                EXISTS(SELECT 1 FROM social_saved_posts sp WHERE sp.post_id=p.id AND sp.user_id=?) AS is_saved
                FROM social_posts p JOIN auth_users u ON u.id=p.user_id
                WHERE (p.user_id=? OR p.audience='public' OR (p.audience='friends' AND EXISTS(
                    SELECT 1 FROM friendships f WHERE (f.user_low=? AND f.user_high=p.user_id) OR (f.user_high=? AND f.user_low=p.user_id)
                ))) AND (?=0 OR EXISTS(SELECT 1 FROM social_saved_posts sp2 WHERE sp2.post_id=p.id AND sp2.user_id=?))
                ORDER BY p.created_at DESC LIMIT ? OFFSET ?""", (user_id,user_id,user_id,user_id,user_id,1 if saved_only else 0,user_id,max(1,min(int(limit),50)),max(0,int(offset)))).fetchall()
            result=[]
            for row in rows:
                item=dict(row)
                item["time"] = time.strftime("%d/%m/%Y %H:%M", time.localtime(item.pop("created_at")))
                item["text"] = item.pop("body")
                item["owner_id"] = item.pop("user_id")
                item["owner"] = "me" if item["owner_id"] == user_id else "other"
                state_row=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(item["owner_id"],)).fetchone()
                try: owner_state=json.loads(state_row["state_json"]) if state_row else {}
                except (TypeError,ValueError): owner_state={}
                item["avatar"]=owner_state.get("avatar","")
                item["liked"] = bool(item.get("my_reaction"))
                counts = {emoji: 0 for emoji in ("❤️","😂","😮","😢","😡","🔥")}
                for reaction_row in db.execute(
                    "SELECT reaction,COUNT(*) AS total FROM social_likes WHERE post_id=? GROUP BY reaction",
                    (row["id"],)
                ).fetchall():
                    if reaction_row["reaction"] in counts:
                        counts[reaction_row["reaction"]] = reaction_row["total"]
                item["reaction_counts"] = counts
                item["comments"]=[dict(c) for c in db.execute("""SELECT c.id,c.body AS text,c.parent_comment_id,u.name,
                    (SELECT COUNT(*) FROM social_comment_likes cl WHERE cl.comment_id=c.id) AS likes,
                    EXISTS(SELECT 1 FROM social_comment_likes cl WHERE cl.comment_id=c.id AND cl.user_id=?) AS liked
                    FROM social_comments c JOIN auth_users u ON u.id=c.user_id
                    WHERE c.post_id=? ORDER BY c.created_at ASC LIMIT 80""", (user_id,row["id"])).fetchall()]
                result.append(item)
            return result

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/api/health":
            self.send_json(200, {"ok": True, "database": DB_PATH.name})
            return
        if self.path == "/api/me":
            user = self.current_user()
            if not user:
                self.send_json(401, {"error": "Sessão não iniciada."})
            else:
                self.send_json(200, {"user": user})
            return
        if self.path == "/api/state":
            user = self.current_user()
            if not user:
                self.send_json(401, {"error": "Inicia sessão para aceder aos teus dados."})
                return
            try:
                state, initialized = load_user_state(user["id"])
                self.send_json(200, {"data": state, "initialized": initialized})
            except Exception:
                traceback.print_exc()
                self.send_json(500, {"error": "Não foi possível carregar os dados da conta."})
            return
        if self.path.startswith("/api/social/"):
            user = self.social_user()
            if not user: return
            from urllib.parse import urlparse, parse_qs
            parsed=urlparse(self.path); route=parsed.path; query=parse_qs(parsed.query)
            if route == "/api/social/feed":
                try:
                    limit=max(1,min(int(query.get("limit",["30"])[0]),50)); offset=max(0,int(query.get("offset",["0"])[0]))
                except (TypeError,ValueError): self.send_json(400,{"error":"Paginação inválida."}); return
                self.send_json(200, {"posts": self.social_feed(user["id"],limit,offset)})
                return
            if route == "/api/social/saved":
                try: offset=max(0,int(query.get("offset",["0"])[0]))
                except (TypeError,ValueError): self.send_json(400,{"error":"Paginação inválida."}); return
                self.send_json(200,{"posts":self.social_feed(user["id"],30,offset,True)}); return
            if route == "/api/social/loops":
                try: target=int(query.get("user_id",[str(user["id"])])[0])
                except (TypeError,ValueError): self.send_json(400,{"error":"Perfil inválido."}); return
                with connect_db() as db:
                    state_row=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(target,)).fetchone()
                    if not state_row: self.send_json(404,{"error":"Perfil não encontrado."}); return
                    try: prefs=json.loads(state_row["state_json"]).get("preferences",{})
                    except (TypeError,ValueError): prefs={}
                    audience=prefs.get("audience","public")
                    low,high=sorted((user["id"],target))
                    friend=target==user["id"] or bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                    if target!=user["id"] and audience!="public" and not (audience=="friends" and friend):
                        self.send_json(403,{"error":"Não tens permissão para ver estes Loops."}); return
                    rows=db.execute("SELECT id,user_id,caption,video_data,mime_type,created_at FROM social_loops WHERE user_id=? AND (audience='public' OR (?=1 AND audience='friends') OR ?=1) ORDER BY created_at DESC LIMIT 12",(target,1 if friend else 0,1 if target==user["id"] else 0)).fetchall()
                self.send_json(200,{"loops":[{**dict(row),"time":time.strftime("%d/%m/%Y %H:%M",time.localtime(row["created_at"]))} for row in rows]}); return
            if route == "/api/social/profile":
                try:
                    target=int(query.get("id",["0"])[0])
                except (TypeError,ValueError):
                    self.send_json(400,{"error":"Identificador de perfil inválido."}); return
                with connect_db() as db:
                    account=db.execute("SELECT id,name FROM auth_users WHERE id=?",(target,)).fetchone()
                    if not account:
                        self.send_json(404,{"error":"Este perfil não foi encontrado."}); return
                    state_row=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(target,)).fetchone()
                    state=json.loads(state_row["state_json"]) if state_row else default_user_state(account["name"])
                    low,high=sorted((user["id"],target)) if target!=user["id"] else (user["id"],user["id"])
                    is_friend=bool(target!=user["id"] and db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                    friend_count=db.execute("SELECT COUNT(*) FROM friendships WHERE user_low=? OR user_high=?",(target,target)).fetchone()[0]
                    friend_rows=db.execute("""SELECT u.id,u.name,(SELECT state_json FROM user_states sx WHERE sx.user_id=u.id) AS profile_state,
                        (SELECT COUNT(*) FROM friendships fm WHERE (fm.user_low=? OR fm.user_high=?)
                         AND EXISTS(SELECT 1 FROM friendships fx WHERE
                           ((fx.user_low=CASE WHEN fm.user_low=? THEN fm.user_high ELSE fm.user_low END AND fx.user_high=u.id)
                           OR (fx.user_high=CASE WHEN fm.user_low=? THEN fm.user_high ELSE fm.user_low END AND fx.user_low=u.id)))) AS mutual_count
                        FROM friendships f JOIN auth_users u ON u.id=CASE WHEN f.user_low=? THEN f.user_high ELSE f.user_low END
                        WHERE f.user_low=? OR f.user_high=? ORDER BY u.name LIMIT 200""",(user["id"],user["id"],user["id"],user["id"],target,target,target)).fetchall()
                    profile_friends=[]
                    for fr in friend_rows:
                        fi=dict(fr)
                        try: fi["avatar"]=json.loads(fi.pop("profile_state") or "{}").get("avatar","")
                        except (TypeError,ValueError): fi["avatar"]=""
                        profile_friends.append(fi)
                    presence_row=db.execute("SELECT last_seen FROM user_presence WHERE user_id=?",(target,)).fetchone()
                    last_seen=float(presence_row["last_seen"]) if presence_row else 0
                    post_audience=state.get("preferences",{}).get("audience","public")
                    can_view_posts=(target==user["id"] or post_audience=="public" or (post_audience=="friends" and is_friend))
                    posts=db.execute("""SELECT p.id,p.user_id,p.body AS text,p.image,p.created_at,
                        (SELECT COUNT(*) FROM social_likes l WHERE l.post_id=p.id) AS likes,
                        (SELECT COUNT(*) FROM social_comments c WHERE c.post_id=p.id) AS comments,
                        (SELECT l.reaction FROM social_likes l WHERE l.post_id=p.id AND l.user_id=?) AS my_reaction
                        FROM social_posts p WHERE p.user_id=? AND ?=1 ORDER BY p.created_at DESC LIMIT 50""",(user["id"],target,1 if can_view_posts else 0)).fetchall()
                    profile_posts=[]
                    for post_row in posts:
                        item=dict(post_row)
                        item["owner_id"]=target
                        item["name"]=state.get("name",account["name"])
                        item["avatar"]=state.get("avatar","")
                        item["time"]=time.strftime("%d/%m/%Y %H:%M",time.localtime(item.pop("created_at")))
                        counts={emoji:0 for emoji in ("❤️","😂","😮","😢","😡","🔥")}
                        for reaction_row in db.execute("SELECT reaction,COUNT(*) AS total FROM social_likes WHERE post_id=? GROUP BY reaction",(item["id"],)).fetchall():
                            if reaction_row["reaction"] in counts: counts[reaction_row["reaction"]]=reaction_row["total"]
                        item["reaction_counts"]=counts
                        item["liked"]=bool(item.get("my_reaction"))
                        item["comments"]=[dict(c) for c in db.execute("""SELECT c.id,c.body AS text,c.parent_comment_id,u.name,
                            (SELECT COUNT(*) FROM social_comment_likes cl WHERE cl.comment_id=c.id) AS likes,
                            EXISTS(SELECT 1 FROM social_comment_likes cl WHERE cl.comment_id=c.id AND cl.user_id=?) AS liked
                            FROM social_comments c JOIN auth_users u ON u.id=c.user_id
                            WHERE c.post_id=? ORDER BY c.created_at ASC LIMIT 120""",(user["id"],item["id"])).fetchall()]
                        profile_posts.append(item)
                loops=[]
                if can_view_posts:
                    loop_rows=db.execute("SELECT id,user_id,caption,mime_type,created_at FROM social_loops WHERE user_id=? ORDER BY created_at DESC LIMIT 40",(target,)).fetchall()
                    loops=[{**dict(row),"time":time.strftime("%d/%m/%Y %H:%M",time.localtime(row["created_at"]))} for row in loop_rows]
                profile_visibility=state.get("preferences",{}).get("profileInfoAudience","public")
                can_view_info=(target==user["id"] or profile_visibility=="public" or (profile_visibility=="friends" and is_friend))
                profile={"id":target,"name":state.get("name",account["name"]),"bio":state.get("bio","") if can_view_info else "","city":state.get("city","") if can_view_info else "","avatar":state.get("avatar",""),"cover":state.get("cover",""),"friend_count":friend_count,"friends":profile_friends,"is_friend":is_friend,"is_me":target==user["id"],"info_visible":can_view_info,"online":bool(last_seen and time.time()-last_seen<90),"last_seen":last_seen or None,"posts":profile_posts,"loops":loops}
                self.send_json(200,{"profile":profile}); return
            if route == "/api/social/chats":
                with connect_db() as db:
                    rows=db.execute("""SELECT u.id,u.name,
                        (SELECT state_json FROM user_states s WHERE s.user_id=u.id) AS profile_state,
                        (SELECT last_seen FROM user_presence pr WHERE pr.user_id=u.id) AS last_seen,
                        (SELECT CASE WHEN m.body<>'' THEN m.body WHEN m.image<>'' THEN '📷 Fotografia' ELSE '' END FROM direct_messages m WHERE (m.sender_id=u.id AND m.receiver_id=?) OR (m.sender_id=? AND m.receiver_id=u.id) ORDER BY m.created_at DESC,m.id DESC LIMIT 1) AS last_message,
                        (SELECT created_at FROM direct_messages m WHERE (m.sender_id=u.id AND m.receiver_id=?) OR (m.sender_id=? AND m.receiver_id=u.id) ORDER BY m.created_at DESC,m.id DESC LIMIT 1) AS last_time,
                        (SELECT COUNT(*) FROM direct_messages m WHERE m.sender_id=u.id AND m.receiver_id=? AND m.read_at IS NULL) AS unread
                        FROM friendships f JOIN auth_users u ON u.id=CASE WHEN f.user_low=? THEN f.user_high ELSE f.user_low END
                        WHERE (f.user_low=? OR f.user_high=?)
                        AND EXISTS(SELECT 1 FROM direct_messages m WHERE (m.sender_id=u.id AND m.receiver_id=?) OR (m.sender_id=? AND m.receiver_id=u.id))
                        ORDER BY last_time DESC""",(user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"])).fetchall()
                chats=[]
                for row in rows:
                    item=dict(row)
                    raw=item.pop("profile_state",None)
                    try: state=json.loads(raw) if raw else {}
                    except (TypeError,ValueError): state={}
                    item["avatar"]=state.get("avatar","")
                    seen=float(item.get("last_seen") or 0);item["online"]=bool(seen and time.time()-seen<90)
                    item["time_label"]=time.strftime("%H:%M",time.localtime(item["last_time"])) if item.get("last_time") else ""
                    chats.append(item)
                self.send_json(200,{"chats":chats}); return
            if route == "/api/social/messages":
                try: target=int(query.get("user_id",["0"])[0])
                except (TypeError,ValueError): self.send_json(400,{"error":"Utilizador inválido."}); return
                if target==user["id"]: self.send_json(400,{"error":"Não podes abrir uma conversa contigo próprio."}); return
                low,high=sorted((user["id"],target))
                with connect_db() as db:
                    friend=db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone()
                    other=db.execute("SELECT id,name FROM auth_users WHERE id=?",(target,)).fetchone()
                    if not other: self.send_json(404,{"error":"Utilizador não encontrado."}); return
                    if not friend: self.send_json(403,{"error":"Só podes enviar mensagens a amigos. Envia ou aceita primeiro um pedido de amizade."}); return
                    rows=db.execute("""SELECT m.id,m.sender_id,m.receiver_id,m.body,m.image,m.created_at,m.read_at,u.name AS sender_name
                        FROM direct_messages m JOIN auth_users u ON u.id=m.sender_id
                        WHERE (m.sender_id=? AND m.receiver_id=?) OR (m.sender_id=? AND m.receiver_id=?)
                        ORDER BY m.created_at ASC,m.id ASC LIMIT 500""",(user["id"],target,target,user["id"])).fetchall()
                    read_time=time.time()
                    db.execute("UPDATE direct_messages SET read_at=? WHERE sender_id=? AND receiver_id=? AND read_at IS NULL",(read_time,target,user["id"]))
                    db.execute("UPDATE notifications SET read_at=? WHERE user_id=? AND kind='message' AND read_at IS NULL AND entity_id IN (SELECT id FROM direct_messages WHERE sender_id=? AND receiver_id=?)",(read_time,user["id"],target,user["id"]))
                self.send_json(200,{"user":{"id":other["id"],"name":other["name"]},"messages":[{**dict(r),"mine":r["sender_id"]==user["id"],"time":time.strftime("%d/%m/%Y %H:%M",time.localtime(r["created_at"]))} for r in rows]}); return
            if route == "/api/social/suggestions":
                # Sugestões equilibradas: amigos em comum primeiro; exclui a própria conta,
                # amizades existentes e pedidos pendentes em qualquer direção. Não altera o esquema da BD.
                with connect_db() as db:
                    rows=db.execute("""SELECT u.id,u.name,
                        (SELECT state_json FROM user_states s WHERE s.user_id=u.id) AS profile_state,
                        (SELECT COUNT(*) FROM friendships mine
                         JOIN friendships theirs ON
                           (theirs.user_low=CASE WHEN mine.user_low=? THEN mine.user_high ELSE mine.user_low END
                            OR theirs.user_high=CASE WHEN mine.user_low=? THEN mine.user_high ELSE mine.user_low END)
                         WHERE (mine.user_low=? OR mine.user_high=?)
                           AND (CASE WHEN theirs.user_low=(CASE WHEN mine.user_low=? THEN mine.user_high ELSE mine.user_low END) THEN theirs.user_high ELSE theirs.user_low END)=u.id
                           AND u.id NOT IN (?,?)) AS mutual_count
                        FROM auth_users u
                        WHERE u.id<>?
                          AND NOT EXISTS(SELECT 1 FROM friendships f WHERE (f.user_low=? AND f.user_high=u.id) OR (f.user_high=? AND f.user_low=u.id))
                          AND NOT EXISTS(SELECT 1 FROM friend_requests r WHERE r.status='pending' AND ((r.sender_id=? AND r.receiver_id=u.id) OR (r.sender_id=u.id AND r.receiver_id=?)))
                        ORDER BY mutual_count DESC, u.name COLLATE NOCASE ASC LIMIT 12""",
                        (user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"],user["id"])).fetchall()
                suggestions=[]
                for row in rows:
                    item=dict(row)
                    try: state=json.loads(item.pop("profile_state") or "{}")
                    except (TypeError,ValueError): state={}
                    item["avatar"]=state.get("avatar","")
                    suggestions.append(item)
                self.send_json(200,{"users":suggestions}); return
            if route == "/api/social/users":
                term=(query.get("q",[""])[0] or "").strip()[:80]
                with connect_db() as db:
                    rows=db.execute("""SELECT u.id,u.name,
                        (SELECT state_json FROM user_states s WHERE s.user_id=u.id) AS profile_state,
                        EXISTS(SELECT 1 FROM friendships f WHERE (f.user_low=? AND f.user_high=u.id) OR (f.user_high=? AND f.user_low=u.id)) AS is_friend,
                        (SELECT status FROM friend_requests r WHERE r.sender_id=? AND r.receiver_id=u.id) AS sent_status,
                        (SELECT status FROM friend_requests r WHERE r.sender_id=u.id AND r.receiver_id=?) AS received_status
                        FROM auth_users u WHERE u.id<>? AND (?='' OR u.name LIKE ?)
                        ORDER BY u.name LIMIT 40""", (user["id"],user["id"],user["id"],user["id"],user["id"],term,'%'+term+'%')).fetchall()
                public_users=[]
                for row in rows:
                    item=dict(row)
                    try: profile_state=json.loads(item.pop("profile_state") or "{}")
                    except (TypeError,ValueError): profile_state={}
                    item["avatar"]=profile_state.get("avatar","")
                    with connect_db() as presence_db: presence_row=presence_db.execute("SELECT last_seen FROM user_presence WHERE user_id=?",(item["id"],)).fetchone()
                    seen=float(presence_row["last_seen"]) if presence_row else 0
                    item["online"]=bool(seen and time.time()-seen<90)
                    public_users.append(item)
                self.send_json(200,{"users":public_users}); return
            if route == "/api/social/presence":
                try: target=int(query.get("user_id",["0"])[0])
                except (TypeError,ValueError): self.send_json(400,{"error":"Utilizador inválido."}); return
                with connect_db() as db: row=db.execute("SELECT last_seen FROM user_presence WHERE user_id=?",(target,)).fetchone()
                seen=float(row["last_seen"]) if row else 0
                self.send_json(200,{"online":bool(seen and time.time()-seen<90),"last_seen":seen or None}); return
            if route == "/api/social/notifications":
                with connect_db() as db:
                    rows=db.execute("""SELECT n.id,n.actor_id,n.kind,n.entity_id,n.body,n.created_at,n.read_at,
                        u.name AS actor_name,s.state_json AS actor_state,
                        CASE WHEN n.kind='message' AND dm.id IS NOT NULL
                             THEN CASE WHEN dm.body<>'' THEN dm.body WHEN dm.image<>'' THEN '📷 Fotografia' ELSE n.body END
                             ELSE n.body END AS preview
                        FROM notifications n LEFT JOIN auth_users u ON u.id=n.actor_id
                        LEFT JOIN user_states s ON s.user_id=n.actor_id
                        LEFT JOIN direct_messages dm ON n.kind='message' AND dm.id=n.entity_id
                        WHERE n.user_id=? ORDER BY n.created_at DESC,n.id DESC LIMIT 100""",(user["id"],)).fetchall()
                    unread=db.execute("SELECT COUNT(*) FROM notifications WHERE user_id=? AND read_at IS NULL AND kind<>'message'",(user["id"],)).fetchone()[0]
                items=[]
                for row in rows:
                    item=dict(row); item["time_label"]=time.strftime("%d/%m · %H:%M",time.localtime(item["created_at"]))
                    raw_state=item.pop("actor_state",None)
                    try: actor_state=json.loads(raw_state) if raw_state else {}
                    except (TypeError,ValueError): actor_state={}
                    item["actor_avatar"]=actor_state.get("avatar","")
                    items.append(item)
                self.send_json(200,{"notifications":items,"unread":unread}); return
            if route == "/api/social/friends":
                try: target=int(query.get("user_id",[str(user["id"])])[0])
                except (TypeError,ValueError): self.send_json(400,{"error":"Perfil inválido."}); return
                with connect_db() as db:
                    account=db.execute("SELECT id FROM auth_users WHERE id=?",(target,)).fetchone()
                    if not account: self.send_json(404,{"error":"Perfil não encontrado."}); return
                    if target!=user["id"]:
                        low,high=sorted((target,user["id"]))
                        is_friend=bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                        st=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(target,)).fetchone()
                        try: visibility=json.loads(st["state_json"]).get("preferences",{}).get("friendListAudience","public") if st else "public"
                        except (TypeError,ValueError): visibility="public"
                        if visibility!="public" and not is_friend:
                            self.send_json(403,{"error":"A lista de amigos deste perfil é privada."}); return
                    rows=db.execute("""SELECT u.id,u.name,
                        (SELECT state_json FROM user_states s WHERE s.user_id=u.id) AS profile_state,
                        (SELECT COUNT(*) FROM friendships fm
                          WHERE (fm.user_low=? OR fm.user_high=?)
                          AND EXISTS(SELECT 1 FROM friendships fx
                            WHERE ((fx.user_low=CASE WHEN fm.user_low=? THEN fm.user_high ELSE fm.user_low END AND fx.user_high=u.id)
                               OR (fx.user_high=CASE WHEN fm.user_low=? THEN fm.user_high ELSE fm.user_low END AND fx.user_low=u.id)))) AS mutual_count
                        FROM friendships f JOIN auth_users u ON u.id=CASE WHEN f.user_low=? THEN f.user_high ELSE f.user_low END
                        WHERE f.user_low=? OR f.user_high=? ORDER BY u.name""",(user["id"],user["id"],user["id"],user["id"],target,target,target)).fetchall()
                    requests=db.execute("""SELECT r.id,r.sender_id,u.name FROM friend_requests r
                        JOIN auth_users u ON u.id=r.sender_id WHERE r.receiver_id=? AND r.status='pending'
                        ORDER BY r.created_at DESC""",(user["id"],)).fetchall() if target==user["id"] else []
                    friends=[]
                    for row in rows:
                        item=dict(row)
                        try: item["avatar"]=json.loads(item.pop("profile_state") or "{}").get("avatar","")
                        except (TypeError,ValueError): item["avatar"]=""
                        friends.append(item)
                self.send_json(200,{"friends":friends,"requests":[dict(r) for r in requests],"owner_id":target}); return
            if route == "/api/social/discover":
                q=str(query.get("q",[""])[0]).strip()[:80]; like="%"+q+"%"
                with connect_db() as db:
                    users=db.execute("SELECT id,name FROM auth_users WHERE name LIKE ? COLLATE NOCASE AND id<>? ORDER BY name LIMIT 20",(like,user["id"])).fetchall() if q else []
                    groups=db.execute("SELECT g.id,g.name,g.description,(SELECT COUNT(*) FROM social_group_members m WHERE m.group_id=g.id) members FROM social_groups g WHERE g.privacy='public' AND (g.name LIKE ? OR g.description LIKE ?) ORDER BY g.created_at DESC LIMIT 20",(like,like)).fetchall() if q else []
                    products=db.execute("SELECT l.id,l.title,l.price,l.currency,l.category,u.name seller FROM market_listings l JOIN auth_users u ON u.id=l.seller_id WHERE l.status='active' AND (l.title LIKE ? OR l.description LIKE ? OR l.category LIKE ?) ORDER BY l.created_at DESC LIMIT 20",(like,like,like)).fetchall() if q else []
                    events=db.execute("SELECT e.id,e.title,e.location,e.starts_at,u.name owner,(SELECT COUNT(*) FROM zyra_event_attendees a WHERE a.event_id=e.id AND a.status='going') attendees FROM zyra_events e JOIN auth_users u ON u.id=e.owner_id WHERE e.visibility='public' AND (e.title LIKE ? OR e.description LIKE ? OR e.location LIKE ?) ORDER BY e.starts_at LIMIT 20",(like,like,like)).fetchall() if q else []
                    posts=db.execute("SELECT p.id,p.body,p.created_at,u.id user_id,u.name FROM social_posts p JOIN auth_users u ON u.id=p.user_id WHERE p.audience='public' AND p.body LIKE ? ORDER BY p.created_at DESC LIMIT 20",(like,)).fetchall() if q else []
                self.send_json(200,{"users":[dict(x) for x in users],"groups":[dict(x) for x in groups],"products":[dict(x) for x in products],"events":[dict(x) for x in events],"posts":[dict(x) for x in posts]}); return
            if route == "/api/social/market":
                with connect_db() as db: rows=db.execute("SELECT l.id,l.seller_id,l.title,l.description,l.price,l.currency,l.category,l.image_data,l.created_at,u.name seller FROM market_listings l JOIN auth_users u ON u.id=l.seller_id WHERE l.status='active' ORDER BY l.created_at DESC LIMIT 100").fetchall()
                self.send_json(200,{"listings":[dict(x) for x in rows]}); return
            if route == "/api/social/events":
                with connect_db() as db: rows=db.execute("SELECT e.id,e.owner_id,e.title,e.description,e.location,e.starts_at,e.visibility,u.name owner,(SELECT COUNT(*) FROM zyra_event_attendees a WHERE a.event_id=e.id AND a.status='going') attendees,COALESCE((SELECT status FROM zyra_event_attendees a2 WHERE a2.event_id=e.id AND a2.user_id=?),'') my_status FROM zyra_events e JOIN auth_users u ON u.id=e.owner_id WHERE e.visibility='public' OR e.owner_id=? ORDER BY e.starts_at LIMIT 100",(user["id"],user["id"])).fetchall()
                self.send_json(200,{"events":[dict(x) for x in rows]}); return
            if route == "/api/social/groups/detail":
                try: gid=int(query.get("id",["0"])[0])
                except ValueError: self.send_json(400,{"error":"Grupo inválido."}); return
                with connect_db() as db:
                    group=db.execute("SELECT g.*,u.name owner_name,(SELECT COUNT(*) FROM social_group_members m WHERE m.group_id=g.id) members,EXISTS(SELECT 1 FROM social_group_members m WHERE m.group_id=g.id AND m.user_id=?) joined,COALESCE((SELECT role FROM social_group_members mr WHERE mr.group_id=g.id AND mr.user_id=?),'') my_role FROM social_groups g JOIN auth_users u ON u.id=g.owner_id WHERE g.id=? AND (g.privacy='public' OR EXISTS(SELECT 1 FROM social_group_members m2 WHERE m2.group_id=g.id AND m2.user_id=?))",(user["id"],user["id"],gid,user["id"])).fetchone()
                    if not group: self.send_json(404,{"error":"Grupo não encontrado ou privado."}); return
                    posts=db.execute("SELECT p.id,p.body,p.image_data,p.media_type,p.created_at,u.id user_id,u.name,(SELECT COUNT(*) FROM social_group_post_likes l WHERE l.post_id=p.id) likes,EXISTS(SELECT 1 FROM social_group_post_likes ml WHERE ml.post_id=p.id AND ml.user_id=?) liked,(SELECT COUNT(*) FROM social_group_post_comments c WHERE c.post_id=p.id) comments FROM social_group_posts p JOIN auth_users u ON u.id=p.user_id WHERE p.group_id=? ORDER BY p.created_at DESC LIMIT 50",(user["id"],gid)).fetchall()
                    post_items=[]
                    for pr in posts:
                        item=dict(pr);item["comments_list"]=[dict(c) for c in db.execute("SELECT c.id,c.body,c.created_at,u.name FROM social_group_post_comments c JOIN auth_users u ON u.id=c.user_id WHERE c.post_id=? ORDER BY c.created_at LIMIT 8",(item["id"],)).fetchall()];post_items.append(item)
                    messages=db.execute("SELECT m.id,m.body,m.created_at,u.id user_id,u.name FROM social_group_messages m JOIN auth_users u ON u.id=m.user_id WHERE m.group_id=? ORDER BY m.created_at DESC LIMIT 100",(gid,)).fetchall()
                    members=[dict(x) for x in db.execute("SELECT m.user_id,m.role,u.name FROM social_group_members m JOIN auth_users u ON u.id=m.user_id WHERE m.group_id=? ORDER BY CASE m.role WHEN 'admin' THEN 0 WHEN 'moderator' THEN 1 ELSE 2 END,u.name",(gid,)).fetchall()] if group["my_role"]=="admin" else []
                self.send_json(200,{"group":dict(group),"posts":post_items,"messages":[dict(x) for x in messages],"members":members}); return
            if route == "/api/social/groups":
                with connect_db() as db:
                    rows=db.execute("""SELECT g.id,g.name,g.description,g.privacy,g.owner_id,g.created_at,g.category,g.cover,g.rules,g.join_approval,u.name AS owner_name,
                        (SELECT COUNT(*) FROM social_group_members m WHERE m.group_id=g.id) AS members,
                        EXISTS(SELECT 1 FROM social_group_members m WHERE m.group_id=g.id AND m.user_id=?) AS joined
                        FROM social_groups g JOIN auth_users u ON u.id=g.owner_id
                        WHERE g.privacy='public' OR EXISTS(SELECT 1 FROM social_group_members m2 WHERE m2.group_id=g.id AND m2.user_id=?)
                        ORDER BY joined DESC,g.created_at DESC LIMIT 100""",(user["id"],user["id"])).fetchall()
                self.send_json(200,{"groups":[dict(r) for r in rows]}); return
            if route == "/api/social/stories":
                with connect_db() as db:
                    rows=db.execute("""SELECT s.id,s.user_id,s.body,s.media_data,s.media_type,s.created_at,u.name,
                        (SELECT state_json FROM user_states st WHERE st.user_id=s.user_id) AS profile_state,
                        (SELECT COUNT(*) FROM social_story_views v WHERE v.story_id=s.id) AS views,
                        EXISTS(SELECT 1 FROM social_story_views v WHERE v.story_id=s.id AND v.user_id=?) AS viewed
                        FROM social_stories s JOIN auth_users u ON u.id=s.user_id
                        WHERE s.expires_at>? AND (s.user_id=? OR s.audience='public' OR (s.audience='friends' AND EXISTS(
                          SELECT 1 FROM friendships f WHERE (f.user_low=? AND f.user_high=s.user_id) OR (f.user_high=? AND f.user_low=s.user_id))))
                        ORDER BY s.created_at DESC LIMIT 100""",(user["id"],time.time(),user["id"],user["id"],user["id"])).fetchall()
                items=[]
                for row in rows:
                    item=dict(row)
                    try: item["avatar"]=json.loads(item.pop("profile_state") or "{}").get("avatar","")
                    except (TypeError,ValueError): item["avatar"]=""
                    items.append(item)
                self.send_json(200,{"stories":items}); return
            if route == "/api/social/professional/dashboard":
                uid = int(user["id"])
                with connect_db() as db:
                    stats = {
                        "publicacoes": db.execute("SELECT COUNT(*) FROM social_posts WHERE user_id=?", (uid,)).fetchone()[0],
                        "fotografias": db.execute("SELECT COUNT(*) FROM social_posts WHERE user_id=? AND image<>''", (uid,)).fetchone()[0],
                        "loops": db.execute("SELECT COUNT(*) FROM social_loops WHERE user_id=?", (uid,)).fetchone()[0],
                        "amigos": db.execute("SELECT COUNT(*) FROM friendships WHERE user_low=? OR user_high=?", (uid, uid)).fetchone()[0],
                        "reacoes_recebidas": db.execute("SELECT COUNT(*) FROM social_likes l JOIN social_posts p ON p.id=l.post_id WHERE p.user_id=?", (uid,)).fetchone()[0],
                        "comentarios_recebidos": db.execute("SELECT COUNT(*) FROM social_comments c JOIN social_posts p ON p.id=c.post_id WHERE p.user_id=?", (uid,)).fetchone()[0],
                        "visualizacoes_loops": db.execute("SELECT COUNT(*) FROM social_loop_views v JOIN social_loops l ON l.id=v.loop_id WHERE l.user_id=?", (uid,)).fetchone()[0],
                    }
                self.send_json(200, {"stats": stats, "professional": True})
                return
            if route == "/api/social/admin/dashboard":
                if not _zyra_admin_allowed(user):
                    self.send_json(403,{"error":"Acesso reservado à administração. Configura ZYRA_ADMIN_EMAILS no servidor."}); return
                with connect_db() as db:
                    stats={"users":db.execute("SELECT COUNT(*) FROM auth_users").fetchone()[0],"posts":db.execute("SELECT COUNT(*) FROM social_posts").fetchone()[0],"loops":db.execute("SELECT COUNT(*) FROM social_loops").fetchone()[0],"groups":db.execute("SELECT COUNT(*) FROM social_groups").fetchone()[0],"pending_reports":db.execute("SELECT COUNT(*) FROM social_reports WHERE status='pending'").fetchone()[0],"stories_active":db.execute("SELECT COUNT(*) FROM social_stories WHERE expires_at>?",(time.time(),)).fetchone()[0]}
                    reports=[dict(r) for r in db.execute("SELECT r.id,r.reason,r.created_at,p.body,u.name AS reporter FROM social_reports r JOIN social_posts p ON p.id=r.post_id JOIN auth_users u ON u.id=r.reporter_id WHERE r.status='pending' ORDER BY r.created_at DESC LIMIT 50").fetchall()]
                self.send_json(200,{"stats":stats,"reports":reports,"admin":True}); return
            self.send_json(404,{"error":"Rota social não encontrada."}); return
        self.send_error(404, "Página não encontrada")

    def do_POST(self):
        if self.path in ("/api/register", "/api/login"):
            try:
                payload = self.read_json()
                email = str(payload.get("email", "")).strip().lower()
                password = str(payload.get("password", ""))
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 254:
                    self.send_json(400, {"error": "Introduz um endereço de e-mail válido."})
                    return
                if len(password) < 8 or len(password) > 128:
                    self.send_json(400, {"error": "A palavra-passe deve ter entre 8 e 128 caracteres."})
                    return

                if self.path == "/api/register":
                    name = str(payload.get("name", "")).strip()
                    if len(name) < 2 or len(name) > 60:
                        self.send_json(400, {"error": "O nome deve ter entre 2 e 60 caracteres."})
                        return
                    salt, digest = password_record(password)
                    try:
                        with connect_db() as db:
                            first_account = db.execute("SELECT COUNT(*) FROM auth_users").fetchone()[0] == 0
                            cur = db.execute(
                                "INSERT INTO auth_users(name,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                                (name, email, digest, salt, time.time())
                            )
                            user_id = cur.lastrowid
                    except sqlite3.IntegrityError:
                        self.send_json(409, {"error": "Este e-mail já tem uma conta. Inicia sessão."})
                        return
                    # Se existir conteúdo da versão anterior no SQLite, transfere-o para a primeira conta criada.
                    migrated = False
                    if first_account:
                        try:
                            if has_saved_state():
                                legacy = load_state()
                                legacy["name"] = name
                                save_user_state(user_id, legacy)
                                migrated = True
                        except Exception:
                            traceback.print_exc()
                    if not migrated:
                        save_user_state(user_id, default_user_state(name))
                else:
                    with connect_db() as db:
                        row = db.execute(
                            "SELECT id,name,email,password_hash,password_salt FROM auth_users WHERE email=? COLLATE NOCASE",
                            (email,)
                        ).fetchone()
                    if not row or not verify_password(password, row["password_salt"], row["password_hash"]):
                        self.send_json(401, {"error": "E-mail ou palavra-passe incorretos."})
                        return
                    user_id = row["id"]
                    name = row["name"]

                token = create_session(user_id)
                self.send_json(200, {"ok": True, "user": {"id": user_id, "name": name, "email": email}}, cookie=token)
            except (ValueError, json.JSONDecodeError) as exc:
                self.send_json(400, {"error": str(exc)})
            except Exception:
                traceback.print_exc()
                self.send_json(500, {"error": "Ocorreu um erro ao criar ou abrir a conta."})
            return

        if self.path == "/api/logout":
            user = self.current_user()
            cookie_header = self.headers.get("Cookie", "")
            token = None
            for part in cookie_header.split(";"):
                if part.strip().startswith("zyra_session="):
                    token = part.strip().split("=", 1)[1]
            if token:
                with connect_db() as db:
                    db.execute("DELETE FROM auth_sessions WHERE token_hash=?", (token_digest(token),))
                    if user:
                        db.execute("UPDATE user_presence SET last_seen=0 WHERE user_id=?", (user["id"],))
            self.send_json(200, {"ok": True}, clear_cookie=True)
            return

        if self.path == "/api/state":
            user = self.current_user()
            if not user:
                self.send_json(401, {"error": "A tua sessão expirou. Inicia sessão novamente."})
                return
            try:
                state = self.read_json()
                save_user_state(user["id"], state)
                self.send_json(200, {"ok": True, "message": "Dados guardados na conta ZYRA."})
            except (ValueError, json.JSONDecodeError) as exc:
                self.send_json(400, {"error": str(exc)})
            except Exception:
                traceback.print_exc()
                self.send_json(500, {"error": "Erro ao guardar os dados da conta."})
            return
        if self.path.startswith("/api/social/"):
            user = self.social_user()
            if not user: return
            try:
                payload=self.read_json()
                if self.path == "/api/social/presence":
                    now=time.time()
                    with connect_db() as db: db.execute("INSERT INTO user_presence(user_id,last_seen) VALUES(?,?) ON CONFLICT(user_id) DO UPDATE SET last_seen=excluded.last_seen",(user["id"],now))
                    self.send_json(200,{"ok":True,"last_seen":now}); return
                if self.path == "/api/social/notifications/read":
                    with connect_db() as db:
                        if payload.get("all"):
                            db.execute("UPDATE notifications SET read_at=? WHERE user_id=? AND read_at IS NULL",(time.time(),user["id"]))
                        else:
                            nid=int(payload.get("id",0))
                            db.execute("UPDATE notifications SET read_at=? WHERE id=? AND user_id=?",(time.time(),nid,user["id"]))
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/loops":
                    caption=str(payload.get("caption","")).strip()
                    video=str(payload.get("video", ""))
                    mime=str(payload.get("mime_type","video/mp4")).lower()
                    if mime not in ("video/mp4","video/webm","video/quicktime"):
                        raise ValueError("Formato não suportado. Usa MP4, WebM ou MOV.")
                    if not video.startswith("data:"+mime+";base64,"):
                        raise ValueError("O vídeo selecionado não é válido.")
                    if len(video.encode("utf-8"))>12*1024*1024:
                        raise ValueError("O Loop é demasiado grande. O limite é 9 MB por vídeo.")
                    if len(caption)>500:
                        raise ValueError("A descrição não pode ultrapassar 500 caracteres.")
                    with connect_db() as db:
                        state_row=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(user["id"],)).fetchone()
                        try: preferences=json.loads(state_row["state_json"]).get("preferences",{}) if state_row else {}
                        except (TypeError,ValueError): preferences={}
                        audience=preferences.get("audience","public")
                        if audience not in ("public","friends","private"): audience="public"
                        cur=db.execute("INSERT INTO social_loops(user_id,caption,video_data,mime_type,audience,created_at) VALUES(?,?,?,?,?,?)",(user["id"],caption,video,mime,audience,time.time()))
                    self.send_json(201,{"ok":True,"loop_id":cur.lastrowid}); return
                if self.path == "/api/social/posts":
                    body=str(payload.get("text","")).strip()
                    image=str(payload.get("image", ""))
                    if not body and not image: raise ValueError("Escreve uma publicação ou escolhe uma imagem.")
                    if len(body)>5000: raise ValueError("A publicação é demasiado longa.")
                    if len(image)>12*1024*1024: raise ValueError("A imagem excede o limite permitido.")
                    if image and not image.startswith("data:image/"): raise ValueError("O ficheiro da publicação não é uma imagem válida.")
                    with connect_db() as db:
                        state_row=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(user["id"],)).fetchone()
                        try: preferences=json.loads(state_row["state_json"]).get("preferences",{}) if state_row else {}
                        except (TypeError,ValueError): preferences={}
                        audience=preferences.get("audience","public")
                        if audience not in ("public","friends","private"): audience="public"
                        cur=db.execute("INSERT INTO social_posts(user_id,body,image,audience,created_at) VALUES(?,?,?,?,?)",(user["id"],body,image,audience,time.time()))
                        post_id=cur.lastrowid
                    self.send_json(201,{"ok":True,"post_id":post_id}); return
                if self.path == "/api/social/loops/delete":
                    loop_id=int(payload.get("loop_id",0))
                    with connect_db() as db:
                        cur=db.execute("DELETE FROM social_loops WHERE id=? AND user_id=?",(loop_id,user["id"]))
                        if cur.rowcount==0: self.send_json(404,{"error":"Loop não encontrado ou não pertence à tua conta."}); return
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/posts/edit":
                    post_id=int(payload.get("post_id",0)); body=str(payload.get("text","" )).strip(); image=str(payload.get("image","")); audience=str(payload.get("audience","public"))
                    if len(body)>5000: raise ValueError("A publicação é demasiado longa.")
                    if image and (not image.startswith("data:image/") or len(image)>12*1024*1024): raise ValueError("Imagem inválida ou demasiado grande.")
                    if not body and not image: raise ValueError("A publicação não pode ficar vazia.")
                    if audience not in ("public","friends","private"): raise ValueError("Privacidade inválida.")
                    with connect_db() as db:
                        cur=db.execute("UPDATE social_posts SET body=?,image=?,audience=? WHERE id=? AND user_id=?",(body,image,audience,post_id,user["id"]))
                        if not cur.rowcount: self.send_json(404,{"error":"Publicação não encontrada ou não pertence à tua conta."}); return
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/posts/delete":
                    post_id=int(payload.get("post_id",0))
                    with connect_db() as db:
                        cur=db.execute("DELETE FROM social_posts WHERE id=? AND user_id=?",(post_id,user["id"]))
                        if not cur.rowcount: self.send_json(404,{"error":"Publicação não encontrada ou não pertence à tua conta."}); return
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/posts/save":
                    post_id=int(payload.get("post_id",0))
                    with connect_db() as db:
                        post=db.execute("SELECT user_id,audience FROM social_posts WHERE id=?",(post_id,)).fetchone()
                        if not post: self.send_json(404,{"error":"Publicação não encontrada."}); return
                        allowed=post["user_id"]==user["id"] or post["audience"]=="public"
                        if not allowed and post["audience"]=="friends":
                            low,high=sorted((post["user_id"],user["id"]))
                            allowed=bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                        if not allowed: self.send_json(403,{"error":"Não tens acesso a esta publicação."}); return
                        exists=db.execute("SELECT 1 FROM social_saved_posts WHERE post_id=? AND user_id=?",(post_id,user["id"])).fetchone()
                        if exists:
                            db.execute("DELETE FROM social_saved_posts WHERE post_id=? AND user_id=?",(post_id,user["id"])); saved=False
                        else:
                            db.execute("INSERT INTO social_saved_posts(post_id,user_id,created_at) VALUES(?,?,?)",(post_id,user["id"],time.time())); saved=True
                    self.send_json(200,{"ok":True,"saved":saved}); return
                if self.path == "/api/social/posts/report":
                    post_id=int(payload.get("post_id",0)); reason=str(payload.get("reason","Outro")).strip()[:300]
                    with connect_db() as db:
                        exists=db.execute("SELECT 1 FROM social_posts WHERE id=?",(post_id,)).fetchone()
                        if not exists: self.send_json(404,{"error":"Publicação não encontrada."}); return
                        try: db.execute("INSERT INTO social_reports(reporter_id,post_id,reason,created_at) VALUES(?,?,?,?)",(user["id"],post_id,reason or "Outro",time.time()))
                        except sqlite3.IntegrityError: self.send_json(409,{"error":"Já denunciaste esta publicação."}); return
                    self.send_json(201,{"ok":True}); return
                if self.path == "/api/social/reaction":
                    post_id=int(payload.get("post_id",0))
                    reaction=str(payload.get("reaction","")).strip()
                    allowed={"❤️","😂","😮","😢","😡","🔥"}
                    if reaction not in allowed:
                        raise ValueError("Escolhe uma das seis reações disponíveis.")
                    with connect_db() as db:
                        post_row=db.execute("SELECT user_id,audience FROM social_posts WHERE id=?",(post_id,)).fetchone()
                        if not post_row:
                            self.send_json(404,{"error":"Publicação não encontrada."}); return
                        if post_row["user_id"]!=user["id"] and post_row["audience"]!="public":
                            low,high=sorted((post_row["user_id"],user["id"]))
                            is_friend=bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                            if post_row["audience"]!="friends" or not is_friend:
                                self.send_json(403,{"error":"Não tens permissão para interagir com esta publicação."}); return
                        current=db.execute(
                            "SELECT reaction FROM social_likes WHERE post_id=? AND user_id=?",
                            (post_id,user["id"])
                        ).fetchone()
                        if current and current["reaction"]==reaction:
                            db.execute("DELETE FROM social_likes WHERE post_id=? AND user_id=?",(post_id,user["id"]))
                            selected=None
                        else:
                            db.execute("""INSERT INTO social_likes(post_id,user_id,created_at,reaction)
                                VALUES(?,?,?,?)
                                ON CONFLICT(post_id,user_id) DO UPDATE SET
                                reaction=excluded.reaction,created_at=excluded.created_at""",
                                (post_id,user["id"],time.time(),reaction))
                            selected=reaction
                            owner=db.execute("SELECT user_id FROM social_posts WHERE id=?",(post_id,)).fetchone()["user_id"]
                            if owner!=user["id"]:
                                create_notification(db,owner,user["id"],"reaction",post_id,"reagiu à tua publicação.",time.time())
                    self.send_json(200,{"ok":True,"reaction":selected}); return
                if self.path == "/api/social/like":
                    post_id=int(payload.get("post_id",0))
                    with connect_db() as db:
                        post_row=db.execute("SELECT user_id,audience FROM social_posts WHERE id=?",(post_id,)).fetchone()
                        if not post_row: self.send_json(404,{"error":"Publicação não encontrada."}); return
                        if post_row["user_id"]!=user["id"] and post_row["audience"]!="public":
                            low,high=sorted((post_row["user_id"],user["id"]))
                            is_friend=bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                            if post_row["audience"]!="friends" or not is_friend:
                                self.send_json(403,{"error":"Não tens permissão para reagir a esta publicação."}); return
                        liked=db.execute("SELECT 1 FROM social_likes WHERE post_id=? AND user_id=?",(post_id,user["id"])).fetchone()
                        if liked:
                            db.execute("DELETE FROM social_likes WHERE post_id=? AND user_id=?",(post_id,user["id"]))
                            active=False
                        else:
                            db.execute("INSERT INTO social_likes(post_id,user_id,created_at) VALUES(?,?,?)",(post_id,user["id"],time.time()))
                            active=True
                        count=db.execute("SELECT COUNT(*) FROM social_likes WHERE post_id=?",(post_id,)).fetchone()[0]
                    self.send_json(200,{"ok":True,"liked":active,"likes":count}); return
                if self.path == "/api/social/comment":
                    post_id=int(payload.get("post_id",0)); body=str(payload.get("text","")).strip()
                    if not body or len(body)>1000: raise ValueError("O comentário deve ter entre 1 e 1000 caracteres.")
                    with connect_db() as db:
                        post_row=db.execute("SELECT user_id,audience FROM social_posts WHERE id=?",(post_id,)).fetchone()
                        if not post_row:
                            self.send_json(404,{"error":"Publicação não encontrada."}); return
                        if post_row["user_id"]!=user["id"] and post_row["audience"]!="public":
                            low,high=sorted((post_row["user_id"],user["id"]))
                            is_friend=bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                            if post_row["audience"]!="friends" or not is_friend:
                                self.send_json(403,{"error":"Não tens permissão para comentar esta publicação."}); return
                        db.execute("INSERT INTO social_comments(post_id,user_id,body,created_at) VALUES(?,?,?,?)",(post_id,user["id"],body,time.time()))
                        owner=db.execute("SELECT user_id FROM social_posts WHERE id=?",(post_id,)).fetchone()["user_id"]
                        if owner!=user["id"]:
                            create_notification(db,owner,user["id"],"comment",post_id,"comentou na tua publicação.",time.time())
                    self.send_json(201,{"ok":True}); return
                if self.path == "/api/social/reply":
                    post_id=int(payload.get("post_id",0)); parent_id=int(payload.get("comment_id",0)); body=str(payload.get("text"," ")).strip()
                    if not body or len(body)>1000: raise ValueError("A resposta deve ter entre 1 e 1000 caracteres.")
                    with connect_db() as db:
                        parent=db.execute("SELECT c.id,c.post_id,c.user_id,p.user_id AS owner_id,p.audience FROM social_comments c JOIN social_posts p ON p.id=c.post_id WHERE c.id=? AND c.post_id=?",(parent_id,post_id)).fetchone()
                        if not parent: self.send_json(404,{"error":"Comentário não encontrado."}); return
                        if parent["owner_id"]!=user["id"] and parent["audience"]!="public":
                            low,high=sorted((parent["owner_id"],user["id"]))
                            friend=bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                            if parent["audience"]!="friends" or not friend: self.send_json(403,{"error":"Não tens permissão para responder nesta publicação."}); return
                        cur=db.execute("INSERT INTO social_comments(post_id,user_id,body,created_at,parent_comment_id) VALUES(?,?,?,?,?)",(post_id,user["id"],body,time.time(),parent_id))
                        if parent["user_id"]!=user["id"]: create_notification(db,parent["user_id"],user["id"],"reply",post_id,"respondeu ao teu comentário.")
                    self.send_json(201,{"ok":True,"comment_id":cur.lastrowid}); return
                if self.path == "/api/social/comment-like":
                    comment_id=int(payload.get("comment_id",0))
                    with connect_db() as db:
                        row=db.execute("SELECT c.id,p.user_id AS owner_id,p.audience FROM social_comments c JOIN social_posts p ON p.id=c.post_id WHERE c.id=?",(comment_id,)).fetchone()
                        if not row:
                            self.send_json(404,{"error":"Comentário não encontrado."}); return
                        if row["owner_id"]!=user["id"] and row["audience"]!="public":
                            low,high=sorted((row["owner_id"],user["id"]))
                            friend=bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                            if row["audience"]!="friends" or not friend:
                                self.send_json(403,{"error":"Não tens permissão para reagir neste comentário."}); return
                        existing=db.execute("SELECT 1 FROM social_comment_likes WHERE comment_id=? AND user_id=?",(comment_id,user["id"])).fetchone()
                        if existing:
                            db.execute("DELETE FROM social_comment_likes WHERE comment_id=? AND user_id=?",(comment_id,user["id"]))
                            active=False
                        else:
                            db.execute("INSERT INTO social_comment_likes(comment_id,user_id,created_at) VALUES(?,?,?)",(comment_id,user["id"],time.time()))
                            active=True
                        total=db.execute("SELECT COUNT(*) FROM social_comment_likes WHERE comment_id=?",(comment_id,)).fetchone()[0]
                    self.send_json(200,{"ok":True,"liked":active,"likes":total}); return
                if self.path == "/api/social/messages":
                    target=int(payload.get("user_id",0)); body=str(payload.get("text","")).strip(); image=str(payload.get("image", ""))
                    if target==user["id"]: raise ValueError("Não podes enviar uma mensagem a ti próprio.")
                    if len(body)>2000: raise ValueError("A mensagem não pode ultrapassar 2000 caracteres.")
                    if image and (not image.startswith("data:image/") or len(image)>8*1024*1024): raise ValueError("A fotografia é inválida ou demasiado grande (máximo aproximado: 6 MB).")
                    if not body and not image: raise ValueError("Escreve uma mensagem ou escolhe uma fotografia.")
                    low,high=sorted((user["id"],target))
                    with connect_db() as db:
                        friend=db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone()
                        if not friend:
                            self.send_json(403,{"error":"Só podes enviar mensagens a pessoas que são tuas amigas na ZYRA."}); return
                        if not db.execute("SELECT 1 FROM auth_users WHERE id=?",(target,)).fetchone():
                            self.send_json(404,{"error":"Utilizador não encontrado."}); return
                        cur=db.execute("INSERT INTO direct_messages(sender_id,receiver_id,body,image,created_at) VALUES(?,?,?,?,?)",(user["id"],target,body,image,time.time()))
                        create_notification(db,target,user["id"],"message",cur.lastrowid,"enviou-te uma mensagem.",time.time())
                    self.send_json(201,{"ok":True,"message_id":cur.lastrowid}); return
                if self.path == "/api/social/market/create":
                    title=str(payload.get("title","")).strip()[:100]; desc=str(payload.get("description","")).strip()[:1500]; category=str(payload.get("category","Outros")).strip()[:40] or "Outros"; image=str(payload.get("image_data","")); currency=str(payload.get("currency","AOA"))
                    try: price=float(payload.get("price",0))
                    except (TypeError,ValueError): raise ValueError("Preço inválido.")
                    if len(title)<3 or price<0 or price>1e12: raise ValueError("Indica um título e preço válidos.")
                    if image and (not image.startswith("data:image/") or len(image)>8*1024*1024): raise ValueError("Fotografia inválida ou demasiado grande.")
                    if currency not in ("AOA","USD","EUR"): raise ValueError("Moeda não suportada.")
                    with connect_db() as db: cur=db.execute("INSERT INTO market_listings(seller_id,title,description,price,currency,category,image_data,created_at) VALUES(?,?,?,?,?,?,?,?)",(user["id"],title,desc,price,currency,category,image,time.time()))
                    self.send_json(201,{"ok":True,"listing_id":cur.lastrowid}); return
                if self.path == "/api/social/market/delete":
                    lid=int(payload.get("listing_id",0))
                    with connect_db() as db:
                        cur=db.execute("UPDATE market_listings SET status='removed' WHERE id=? AND seller_id=?",(lid,user["id"]))
                        if not cur.rowcount: self.send_json(404,{"error":"Anúncio não encontrado ou não pertence à tua conta."}); return
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/market/contact":
                    lid=int(payload.get("listing_id",0)); body=str(payload.get("text","")).strip()[:1000]
                    if not body: raise ValueError("Escreve uma mensagem ao vendedor.")
                    with connect_db() as db:
                        listing=db.execute("SELECT seller_id FROM market_listings WHERE id=? AND status='active'",(lid,)).fetchone()
                        if not listing: self.send_json(404,{"error":"Anúncio indisponível."}); return
                        if listing["seller_id"]==user["id"]: self.send_json(400,{"error":"Este anúncio é teu."}); return
                        db.execute("INSERT INTO market_messages(listing_id,sender_id,body,created_at) VALUES(?,?,?,?)",(lid,user["id"],body,time.time()))
                        create_notification(db,listing["seller_id"],user["id"],"market",lid,"enviou uma mensagem sobre um anúncio.",time.time())
                    self.send_json(201,{"ok":True}); return
                if self.path == "/api/social/events/create":
                    title=str(payload.get("title","")).strip()[:120]; desc=str(payload.get("description","")).strip()[:2000]; location=str(payload.get("location","")).strip()[:180]; starts=str(payload.get("starts_at","")).strip()
                    if len(title)<3 or not starts: raise ValueError("Indica o nome e a data do evento.")
                    from datetime import datetime
                    try: datetime.fromisoformat(starts)
                    except ValueError: raise ValueError("Data e hora do evento inválidas.")
                    with connect_db() as db: cur=db.execute("INSERT INTO zyra_events(owner_id,title,description,location,starts_at,created_at) VALUES(?,?,?,?,?,?)",(user["id"],title,desc,location,starts,time.time()))
                    self.send_json(201,{"ok":True,"event_id":cur.lastrowid}); return
                if self.path == "/api/social/events/rsvp":
                    eid=int(payload.get("event_id",0)); status=str(payload.get("status","going"))
                    if status not in ("going","interested","cancelled"): raise ValueError("Resposta inválida.")
                    with connect_db() as db:
                        if not db.execute("SELECT 1 FROM zyra_events WHERE id=? AND visibility='public'",(eid,)).fetchone(): self.send_json(404,{"error":"Evento não encontrado."}); return
                        if status=="cancelled": db.execute("DELETE FROM zyra_event_attendees WHERE event_id=? AND user_id=?",(eid,user["id"]))
                        else: db.execute("INSERT INTO zyra_event_attendees(event_id,user_id,status,updated_at) VALUES(?,?,?,?) ON CONFLICT(event_id,user_id) DO UPDATE SET status=excluded.status,updated_at=excluded.updated_at",(eid,user["id"],status,time.time()))
                    self.send_json(200,{"ok":True,"status":status}); return
                if self.path == "/api/social/groups/message":
                    gid=int(payload.get("group_id",0)); body=str(payload.get("text","")).strip()
                    if not body or len(body)>2000: raise ValueError("A mensagem deve ter entre 1 e 2000 caracteres.")
                    with connect_db() as db:
                        member=db.execute("SELECT 1 FROM social_group_members WHERE group_id=? AND user_id=?",(gid,user["id"])).fetchone()
                        if not member: self.send_json(403,{"error":"Só os membros podem conversar neste grupo."}); return
                        cur=db.execute("INSERT INTO social_group_messages(group_id,user_id,body,created_at) VALUES(?,?,?,?)",(gid,user["id"],body,time.time()))
                    self.send_json(201,{"ok":True,"message_id":cur.lastrowid}); return
                if self.path == "/api/social/groups/create":
                    name=str(payload.get("name","")).strip()[:80]; description=str(payload.get("description","")).strip()[:500]; privacy=str(payload.get("privacy","public")); category=str(payload.get("category","Geral")).strip()[:50]; rules=str(payload.get("rules","")).strip()[:2000]; cover=str(payload.get("cover",""))
                    if len(name)<3: raise ValueError("O nome do grupo deve ter pelo menos 3 caracteres.")
                    if privacy not in ("public","private"): raise ValueError("Privacidade do grupo inválida.")
                    if cover and (not cover.startswith("data:image/") or len(cover)>7*1024*1024): raise ValueError("A fotografia da capa é inválida ou demasiado grande.")
                    with connect_db() as db:
                        cur=db.execute("INSERT INTO social_groups(name,description,privacy,owner_id,created_at,category,rules,cover,join_approval) VALUES(?,?,?,?,?,?,?,?,?)",(name,description,privacy,user["id"],time.time(),category,rules,cover,1 if privacy=="private" else 0))
                        db.execute("INSERT INTO social_group_members(group_id,user_id,role,joined_at) VALUES(?,?,?,?)",(cur.lastrowid,user["id"],"admin",time.time()))
                    self.send_json(201,{"ok":True,"group_id":cur.lastrowid}); return
                if self.path == "/api/social/groups/join":
                    gid=int(payload.get("group_id",0))
                    with connect_db() as db:
                        group=db.execute("SELECT privacy FROM social_groups WHERE id=?",(gid,)).fetchone()
                        if not group: self.send_json(404,{"error":"Grupo não encontrado."}); return
                        if group["privacy"]=="private": self.send_json(403,{"error":"Este grupo é privado; é necessário convite."}); return
                        db.execute("INSERT OR IGNORE INTO social_group_members(group_id,user_id,role,joined_at) VALUES(?,?,?,?)",(gid,user["id"],"member",time.time()))
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/groups/leave":
                    gid=int(payload.get("group_id",0))
                    with connect_db() as db:
                        db.execute("DELETE FROM social_group_members WHERE group_id=? AND user_id=? AND role<>'admin'",(gid,user["id"]))
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/groups/post":
                    gid=int(payload.get("group_id",0)); body=str(payload.get("text","")).strip(); media=str(payload.get("media",""))
                    if len(body)>3000: raise ValueError("A publicação não pode ultrapassar 3000 caracteres.")
                    media_type=str(payload.get("media_type",""))
                    if media and (not (media.startswith("data:image/") or media.startswith("data:video/")) or len(media)>9*1024*1024): raise ValueError("A fotografia ou o Loop é inválido ou demasiado grande.")
                    if not body and not media: raise ValueError("Escreve algo ou escolhe uma fotografia/Loop.")
                    with connect_db() as db:
                        member=db.execute("SELECT 1 FROM social_group_members WHERE group_id=? AND user_id=?",(gid,user["id"])).fetchone()
                        if not member: self.send_json(403,{"error":"Tens de pertencer ao grupo para publicar."}); return
                        cur=db.execute("INSERT INTO social_group_posts(group_id,user_id,body,created_at,image_data,media_type) VALUES(?,?,?,?,?,?)",(gid,user["id"],body,time.time(),media,media_type))
                    self.send_json(201,{"ok":True,"post_id":cur.lastrowid}); return
                if self.path == "/api/social/groups/post/like":
                    pid=int(payload.get("post_id",0))
                    with connect_db() as db:
                        row=db.execute("SELECT p.group_id FROM social_group_posts p JOIN social_group_members m ON m.group_id=p.group_id AND m.user_id=? WHERE p.id=?",(user["id"],pid)).fetchone()
                        if not row: self.send_json(404,{"error":"Publicação não encontrada ou sem acesso."}); return
                        exists=db.execute("SELECT 1 FROM social_group_post_likes WHERE post_id=? AND user_id=?",(pid,user["id"])).fetchone()
                        if exists: db.execute("DELETE FROM social_group_post_likes WHERE post_id=? AND user_id=?",(pid,user["id"])); liked=False
                        else: db.execute("INSERT INTO social_group_post_likes(post_id,user_id,created_at) VALUES(?,?,?)",(pid,user["id"],time.time())); liked=True
                        total=db.execute("SELECT COUNT(*) FROM social_group_post_likes WHERE post_id=?",(pid,)).fetchone()[0]
                    self.send_json(200,{"ok":True,"liked":liked,"likes":total}); return
                if self.path == "/api/social/groups/post/comment":
                    pid=int(payload.get("post_id",0)); body=str(payload.get("text","")).strip()
                    if not body or len(body)>1000: raise ValueError("O comentário deve ter entre 1 e 1000 caracteres.")
                    with connect_db() as db:
                        row=db.execute("SELECT p.group_id FROM social_group_posts p JOIN social_group_members m ON m.group_id=p.group_id AND m.user_id=? WHERE p.id=?",(user["id"],pid)).fetchone()
                        if not row: self.send_json(404,{"error":"Publicação não encontrada ou sem acesso."}); return
                        cur=db.execute("INSERT INTO social_group_post_comments(post_id,user_id,body,created_at) VALUES(?,?,?,?)",(pid,user["id"],body,time.time()))
                    self.send_json(201,{"ok":True,"comment_id":cur.lastrowid}); return
                if self.path == "/api/social/groups/admin":
                    gid=int(payload.get("group_id",0)); action=str(payload.get("action","")); target=int(payload.get("user_id",0)); pid=int(payload.get("post_id",0))
                    with connect_db() as db:
                        actor=db.execute("SELECT role FROM social_group_members WHERE group_id=? AND user_id=?",(gid,user["id"])).fetchone()
                        if not actor or actor["role"]!="admin": self.send_json(403,{"error":"Apenas o administrador pode executar esta ação."}); return
                        if action=="remove_member":
                            if target==user["id"]: self.send_json(400,{"error":"Não podes remover a tua própria conta por aqui."}); return
                            db.execute("DELETE FROM social_group_members WHERE group_id=? AND user_id=?",(gid,target))
                        elif action=="make_moderator": db.execute("UPDATE social_group_members SET role='moderator' WHERE group_id=? AND user_id=? AND role='member'",(gid,target))
                        elif action=="remove_moderator": db.execute("UPDATE social_group_members SET role='member' WHERE group_id=? AND user_id=? AND role='moderator'",(gid,target))
                        elif action=="delete_post": db.execute("DELETE FROM social_group_posts WHERE id=? AND group_id=?",(pid,gid))
                        else: self.send_json(400,{"error":"Ação inválida."}); return
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/stories/create":
                    body=str(payload.get("text","")).strip()[:500]; media=str(payload.get("media", "")); media_type=str(payload.get("media_type","text")); audience=str(payload.get("audience","friends"))
                    if audience not in ("public","friends","private"): raise ValueError("Privacidade inválida.")
                    if media and (not media.startswith("data:image/") or len(media)>8*1024*1024): raise ValueError("Imagem da história inválida ou demasiado grande.")
                    if not body and not media: raise ValueError("Adiciona texto ou uma fotografia à história.")
                    with connect_db() as db:
                        cur=db.execute("INSERT INTO social_stories(user_id,body,media_data,media_type,audience,created_at,expires_at) VALUES(?,?,?,?,?,?,?)",(user["id"],body,media,media_type,audience,time.time(),time.time()+86400))
                    self.send_json(201,{"ok":True,"story_id":cur.lastrowid}); return
                if self.path == "/api/social/stories/view":
                    sid=int(payload.get("story_id",0))
                    with connect_db() as db:
                        story=db.execute("SELECT user_id,audience FROM social_stories WHERE id=? AND expires_at>?",(sid,time.time())).fetchone()
                        if not story: self.send_json(404,{"error":"História expirada ou não encontrada."}); return
                        owner=story["user_id"]; low,high=sorted((owner,user["id"]))
                        friend=owner==user["id"] or bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                        if owner!=user["id"] and story["audience"]=="private" or (owner!=user["id"] and story["audience"]=="friends" and not friend): self.send_json(403,{"error":"Não podes ver esta história."}); return
                        db.execute("INSERT OR IGNORE INTO social_story_views(story_id,user_id,viewed_at) VALUES(?,?,?)",(sid,user["id"],time.time()))
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/loop/react":
                    lid=int(payload.get("loop_id",0))
                    with connect_db() as db:
                        row=db.execute("SELECT user_id,audience FROM social_loops WHERE id=?",(lid,)).fetchone()
                        if not row: self.send_json(404,{"error":"Loop não encontrado."}); return
                        owner=row["user_id"]; low,high=sorted((owner,user["id"]))
                        friend=owner==user["id"] or bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                        if owner!=user["id"] and row["audience"]=="private" or (owner!=user["id"] and row["audience"]=="friends" and not friend): self.send_json(403,{"error":"Não podes reagir a este Loop."}); return
                        existing=db.execute("SELECT 1 FROM social_loop_likes WHERE loop_id=? AND user_id=?",(lid,user["id"])).fetchone()
                        if existing: db.execute("DELETE FROM social_loop_likes WHERE loop_id=? AND user_id=?",(lid,user["id"])); active=False
                        else: db.execute("INSERT INTO social_loop_likes(loop_id,user_id,created_at) VALUES(?,?,?)",(lid,user["id"],time.time())); active=True
                        total=db.execute("SELECT COUNT(*) FROM social_loop_likes WHERE loop_id=?",(lid,)).fetchone()[0]
                    self.send_json(200,{"ok":True,"liked":active,"likes":total}); return
                if self.path == "/api/social/loop/comment":
                    lid=int(payload.get("loop_id",0)); body=str(payload.get("text","")).strip()
                    if not body or len(body)>1000: raise ValueError("O comentário deve ter entre 1 e 1000 caracteres.")
                    with connect_db() as db:
                        row=db.execute("SELECT user_id,audience FROM social_loops WHERE id=?",(lid,)).fetchone()
                        if not row: self.send_json(404,{"error":"Loop não encontrado."}); return
                        owner=row["user_id"]; low,high=sorted((owner,user["id"]))
                        friend=owner==user["id"] or bool(db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone())
                        if owner!=user["id"] and row["audience"]=="private" or (owner!=user["id"] and row["audience"]=="friends" and not friend): self.send_json(403,{"error":"Não podes comentar este Loop."}); return
                        cur=db.execute("INSERT INTO social_loop_comments(loop_id,user_id,body,created_at) VALUES(?,?,?,?)",(lid,user["id"],body,time.time()))
                    self.send_json(201,{"ok":True,"comment_id":cur.lastrowid}); return
                if self.path == "/api/social/loop/view":
                    lid=int(payload.get("loop_id",0))
                    with connect_db() as db:
                        db.execute("INSERT OR IGNORE INTO social_loop_views(loop_id,user_id,viewed_at) VALUES(?,?,?)",(lid,user["id"],time.time()))
                        views=db.execute("SELECT COUNT(*) FROM social_loop_views WHERE loop_id=?",(lid,)).fetchone()[0]
                    self.send_json(200,{"ok":True,"views":views}); return
                if self.path == "/api/social/friend/remove":
                    target=int(payload.get("user_id",0)); low,high=sorted((target,user["id"]))
                    with connect_db() as db:
                        cur=db.execute("DELETE FROM friendships WHERE user_low=? AND user_high=?",(low,high))
                        if not cur.rowcount: self.send_json(404,{"error":"Amizade não encontrada."}); return
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/block":
                    target=int(payload.get("user_id",0))
                    if target==user["id"]: raise ValueError("Não podes bloquear a tua própria conta.")
                    with connect_db() as db:
                        db.execute("INSERT OR IGNORE INTO social_blocks(blocker_id,blocked_id,created_at) VALUES(?,?,?)",(user["id"],target,time.time()))
                        low,high=sorted((target,user["id"]))
                        db.execute("DELETE FROM friendships WHERE user_low=? AND user_high=?",(low,high))
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/admin/report":
                    if not _zyra_admin_allowed(user): self.send_json(403,{"error":"Acesso reservado à administração."}); return
                    rid=int(payload.get("report_id",0)); action=str(payload.get("action","reviewed"))
                    if action not in ("reviewed","dismissed"): raise ValueError("Ação administrativa inválida.")
                    with connect_db() as db:
                        db.execute("UPDATE social_reports SET status=? WHERE id=?",(action,rid))
                        db.execute("INSERT INTO social_admin_actions(admin_id,action,target_type,target_id,details,created_at) VALUES(?,?,?,?,?,?)",(user["id"],action,"report",rid,"Revisão de denúncia",time.time()))
                    self.send_json(200,{"ok":True}); return
                if self.path == "/api/social/friend-request":
                    target=int(payload.get("user_id",0))
                    if target==user["id"]: raise ValueError("Não podes enviar um pedido a ti próprio.")
                    with connect_db() as db:
                        if not db.execute("SELECT 1 FROM auth_users WHERE id=?",(target,)).fetchone():
                            self.send_json(404,{"error":"Utilizador não encontrado."}); return
                        target_state=db.execute("SELECT state_json FROM user_states WHERE user_id=?",(target,)).fetchone()
                        if target_state:
                            target_prefs=json.loads(target_state["state_json"]).get("preferences",{})
                            if target_prefs.get("friendRequests", True) is False:
                                self.send_json(403,{"error":"Este utilizador não está a aceitar pedidos de amizade."}); return
                        saved_prefs=db.execute("SELECT preferences_json FROM zyra_user_preferences WHERE user_id=?",(target,)).fetchone()
                        if saved_prefs and json.loads(saved_prefs["preferences_json"]).get("friend_requests") is False:
                            self.send_json(403,{"error":"Este utilizador não está a aceitar pedidos de amizade."}); return
                        low,high=sorted((target,user["id"]))
                        if db.execute("SELECT 1 FROM friendships WHERE user_low=? AND user_high=?",(low,high)).fetchone():
                            self.send_json(409,{"error":"Já são amigos."}); return
                        pending=db.execute("SELECT id FROM friend_requests WHERE sender_id=? AND receiver_id=? AND status='pending'",(target,user["id"])).fetchone()
                        if pending:
                            db.execute("UPDATE friend_requests SET status='accepted' WHERE id=?",(pending["id"],))
                            db.execute("INSERT OR IGNORE INTO friendships(user_low,user_high,created_at) VALUES(?,?,?)",(low,high,time.time()))
                            self.send_json(200,{"ok":True,"accepted":True}); return
                        try:
                            db.execute("INSERT INTO friend_requests(sender_id,receiver_id,status,created_at) VALUES(?,?,'pending',?)",(user["id"],target,time.time()))
                            create_notification(db,target,user["id"],"friend_request",None,"enviou-te um pedido de amizade.",time.time())
                        except sqlite3.IntegrityError:
                            db.execute("UPDATE friend_requests SET status='pending',created_at=? WHERE sender_id=? AND receiver_id=?",(time.time(),user["id"],target))
                    self.send_json(201,{"ok":True}); return
                if self.path == "/api/social/respond":
                    request_id=int(payload.get("request_id",0)); accept=bool(payload.get("accept"))
                    with connect_db() as db:
                        req=db.execute("SELECT sender_id,receiver_id FROM friend_requests WHERE id=? AND receiver_id=? AND status='pending'",(request_id,user["id"])).fetchone()
                        if not req: self.send_json(404,{"error":"Pedido não encontrado."}); return
                        db.execute("UPDATE friend_requests SET status=? WHERE id=?",("accepted" if accept else "declined",request_id))
                        if accept:
                            low,high=sorted((req["sender_id"],req["receiver_id"]))
                            db.execute("INSERT OR IGNORE INTO friendships(user_low,user_high,created_at) VALUES(?,?,?)",(low,high,time.time()))
                            create_notification(db,req["sender_id"],user["id"],"friend_accepted",None,"aceitou o teu pedido de amizade.",time.time())
                    self.send_json(200,{"ok":True}); return
                self.send_json(404,{"error":"Ação social não encontrada."})
            except (ValueError,TypeError,json.JSONDecodeError) as exc:
                self.send_json(400,{"error":str(exc)})
            except Exception:
                traceback.print_exc(); self.send_json(500,{"error":"Não foi possível concluir a ação social."})
            return
        self.send_error(404, "Endpoint não encontrado")

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


# V5.23 — atualização visual solicitada: ícones de interação e painel Criar ao estilo V5.14.
# Não altera endpoints, autenticação, sessão, tabelas ou migrações.
HTML = HTML.replace('<title>ZYRA — V5.18</title>', '<title>ZYRA — V5.23</title>').replace('<title>ZYRA — V5.22</title>', '<title>ZYRA — V5.23</title>')
HTML = HTML.replace('<small>Partilha uma imagem e uma mensagem</small>', '').replace('<small>Publica um vídeo curto</small>', '')
HTML = HTML.replace('</body></html>', r"""
<style>
/* Barra de interação inspirada nos quatro símbolos enviados: coração, comentário,
   avião de papel e marcador. Mantém a paleta roxo/rosa da ZYRA. */
.zyra-post-actions{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));align-items:stretch;gap:3px!important;padding:8px 5px!important}
.zyra-post-actions .zyra-v523-action{min-width:0;min-height:47px;display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:5px 2px!important;border:0!important;border-radius:12px;background:transparent;color:#e8d9f2}
.zyra-post-actions .zyra-v523-action:active{background:#48245d}
.zyra-post-actions .zyra-v523-action.is-active{color:#f04acb}
.zyra-post-actions .zyra-v523-action svg{width:23px;height:23px;display:block;fill:currentColor;stroke:currentColor;stroke-width:1.4;stroke-linecap:round;stroke-linejoin:round}
.zyra-post-actions .zyra-v523-action .zyra-action-label{font-size:10px;line-height:1.15;white-space:nowrap;color:inherit}
.zyra-post-actions .zyra-v523-action.zyra-heart-action svg{width:25px;height:25px}
.zyra-post-actions .zyra-v523-action.zyra-save-action svg{fill:none;stroke-width:2}
.zyra-post-actions .zyra-v523-action.zyra-save-action.is-active svg{fill:currentColor}
.zyra-reaction-picker{z-index:3;position:relative;justify-content:center;gap:8px;padding:9px 6px;background:#21132f;border:1px solid #58306d;border-radius:16px;margin:4px 8px}
.zyra-reaction-choice{font-size:23px!important;min-width:36px;min-height:36px;border-radius:50%!important;background:#392348!important;border:1px solid #75438c!important}
/* Painel de criação: cartões grandes, sem descrições pequenas, como a referência V5.14. */
#createChoiceModal .modal{padding:24px 20px calc(24px + env(safe-area-inset-bottom));border-radius:26px 26px 0 0}
#createChoiceModal .modal h2{font-size:27px;margin-bottom:12px}
#createChoiceModal .modal>p.small{font-size:15px;margin:0 0 23px;color:#cdbbd9}
#createChoiceModal .create-choice-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
#createChoiceModal .create-choice{min-height:205px;padding:22px 10px 19px;border-radius:24px;border:1px solid #674080;background:linear-gradient(145deg,#29183a,#1b1028);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center;box-shadow:inset 0 1px #ffffff0a}
#createChoiceModal .create-choice:active{transform:scale(.985);border-color:#d044e8}
#createChoiceModal .create-choice>span{font-size:54px;line-height:1.1;display:grid;place-items:center;min-height:66px}
#createChoiceModal .create-choice:nth-child(2)>span{width:76px;height:76px;min-height:76px;border-radius:13px;background:#ff9900;color:white;font-size:47px;box-shadow:0 5px 14px #ff8a0033}
#createChoiceModal .create-choice>b{font-size:19px;line-height:1.2}
#createChoiceModal .create-choice small{display:none!important}
#createChoiceModal .modalactions{margin-top:19px}
#createChoiceModal .modalactions button{min-height:52px;border-radius:16px;font-size:17px}
@media(max-width:380px){#createChoiceModal .modal{padding-left:13px;padding-right:13px}#createChoiceModal .create-choice{min-height:184px;padding:16px 7px}#createChoiceModal .create-choice>b{font-size:16px}}
</style>
<script>
/* O HTML base continua responsável pelos dados e comentários; só substituímos a barra visual. */
(function(){
  const previousCard=window.socialPostCard;
  if(typeof previousCard==='function'){
    window.socialPostCard=function(post){
      let html=previousCard(post);
      const id=Number(post.id);
      const selected=!!post.my_reaction;
      const actions=`<div class="postactions zyra-post-actions">
        <button class="zyra-v523-action zyra-heart-action ${selected?'is-active':''}" title="Gostar / manter premido para escolher uma reação" aria-label="Gostar; manter premido para escolher uma reação" onpointerdown="startZYRAReactionHold(${id})" onpointerup="cancelZYRAReactionHold()" onpointerleave="cancelZYRAReactionHold()" onpointercancel="cancelZYRAReactionHold()" oncontextmenu="event.preventDefault()" onclick="handleZYRAHeartClick(event,${id})">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 4.8a5.5 5.5 0 0 0-7.8 0L12 5.9l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8l1.1 1.1L12 21l7.8-7.3 1.1-1.1a5.5 5.5 0 0 0-.1-7.8Z"/></svg>
          <span class="zyra-action-label">Gostar</span>
        </button>
        <button class="zyra-v523-action" title="Comentar" aria-label="Comentar" onclick="toggleComments('comments-social-${id}')">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3C6.5 3 2 6.8 2 11.5c0 2.2 1 4.2 2.7 5.7L4 21l4.2-2.1c1.2.4 2.5.6 3.8.6 5.5 0 10-3.8 10-8.5S17.5 3 12 3Z"/></svg>
          <span class="zyra-action-label">Comentar</span>
        </button>
        <button class="zyra-v523-action" title="Partilhar" aria-label="Partilhar" onclick="sharePost(${id})">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.7 2.3 14.8 21c-.4 1-1.8 1.1-2.3.1l-3.2-6.4 6.2-7.1-7.1 6.2-6.4-3.2c-1-.5-.9-1.9.1-2.3l18.7-6.9c.6-.2 1.1.3.9.9Z"/></svg>
          <span class="zyra-action-label">Partilhar</span>
        </button>
        <button class="zyra-v523-action zyra-save-action ${post.is_saved?'is-active':''}" title="Guardar" aria-label="Guardar publicação" onclick="toggleSocialSaved(${id},this)">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3.5h12a1 1 0 0 1 1 1V21l-7-4.5L5 21V4.5a1 1 0 0 1 1-1Z"/></svg>
          <span class="zyra-action-label">${post.is_saved?'Guardado':'Guardar'}</span>
        </button>
      </div>`;
      const re=/<div class="postactions zyra-post-actions">[\s\S]*?<\/div>/;
      if(re.test(html)) html=html.replace(re,actions);
      return html;
    };
  }
  const modal=document.getElementById('createChoiceModal');
  if(modal){
    const subtitle=modal.querySelector('.modal>p.small');
    if(subtitle)subtitle.textContent='O que queres criar hoje?';
    modal.querySelectorAll('.create-choice small').forEach(el=>el.remove());
  }
})();
</script>
</body></html>""")



# V5.23.1 — pequenos ajustes seguros: ícone vetorial e comentários sempre atualizados.
HTML = HTML.replace("</body></html>", r"""<script>
/* Mantém a abertura atual da folha de comentários e atualiza os dados a partir do servidor. */
const zyraOpenCommentsSheetV523 = window.openCommentsSheet;
window.openCommentsSheet = function(postId) {
  if (typeof zyraOpenCommentsSheetV523 !== "function") return;
  zyraOpenCommentsSheetV523(postId);
  const requestedPostId = Number(postId);
  socialRequest("/api/social/feed")
    .then(result => {
      const freshPost = (result.posts || []).find(post => Number(post.id) === requestedPostId);
      if (!freshPost) {
        window.zyraCommentCache = window.zyraCommentCache || {};
        window.zyraCommentCache[requestedPostId] = [];
        if (Number(activeCommentPostId) === requestedPostId) {
          activeCommentCache = [];
          renderCommentSheet();
        }
        return;
      }
      window.zyraCommentCache = window.zyraCommentCache || {};
      window.zyraCommentCache[requestedPostId] = freshPost.comments || [];
      if (Number(activeCommentPostId) === requestedPostId) {
        activeCommentCache = freshPost.comments || [];
        renderCommentSheet();
      }
    })
    .catch(error => toast(error.message || "Não foi possível atualizar os comentários."));
};

/* Valida o identificador e preserva o fluxo de abertura da conversa existente. */
const zyraOpenChatV523 = window.openChat;
window.openChat = async function(userId, displayName) {
  const targetId = Number(userId);
  if (!Number.isSafeInteger(targetId) || targetId <= 0) {
    toast("Não foi possível identificar esta conversa.");
    return;
  }
  if (typeof zyraOpenChatV523 !== "function") {
    toast("A função de conversas não está disponível.");
    return;
  }
  try {
    await zyraOpenChatV523(targetId, displayName);
  } catch (error) {
    toast(error.message || "Não foi possível abrir esta conversa.");
  }
};
</script>
</body></html>""")



# V5.23.2 — composer, comentários, entrada em SMS e contador de mensagens não lidas.
HTML = HTML.replace(
    'class="composer-tool" onclick="openPhotoComposer()" aria-label="Adicionar fotografia"',
    'class="photoBtn" onclick="openPhotoComposer()" aria-label="Adicionar fotografia"'
)
HTML = HTML.replace(
    'aria-label="Conversas" onclick="go(\\\'messages\\\',this)">',
    'aria-label="Conversas" onclick="go(\\\'messages\\\',this)">'
)
HTML = HTML.replace("</body></html>", r"""
<style>
.composer-expanded{display:flex;align-items:center;gap:10px;padding:12px;border-radius:24px}
.composer-expanded .composer-main{display:flex;align-items:center;gap:10px;min-width:0;flex:1}
.composer-expanded #quickPostText{height:58px;min-height:58px;border-radius:32px;padding:0 20px;font-size:clamp(15px,4vw,20px)}
.composer-expanded .composer-tools{margin:0;flex:0 0 auto}
.photoBtn{display:flex;align-items:center;justify-content:center;gap:9px;min-height:54px;padding:0 19px;border:0;border-radius:30px;background:linear-gradient(105deg,#861cff,#ed28c6);color:#fff;font-weight:800;font-size:17px;white-space:nowrap}
.photoBtn .svgicon{width:29px;height:29px;stroke-width:2.2}
#messageTabBadge{position:absolute;top:0;right:calc(50% - 25px)}
@media(max-width:390px){.composer-expanded{gap:7px;padding:8px}.composer-expanded .avatar{width:42px;height:42px;flex-basis:42px}.composer-expanded #quickPostText{padding:0 13px;font-size:14px}.photoBtn{min-height:48px;padding:0 12px;font-size:15px;gap:6px}.photoBtn .svgicon{width:25px;height:25px}}
</style>
<script>
/* Comentar: abrir a folha e disponibilizar imediatamente o campo de escrita. */
const zyraToggleCommentsFix = window.toggleComments;
window.toggleComments = function(value){
  const m=String(value||"").match(/comments-social-(\d+)|(\d+)/);
  const id=m?Number(m[1]||m[2]):0;
  if(id && typeof window.openCommentsSheet==="function"){window.openCommentsSheet(id);return;}
  if(typeof zyraToggleCommentsFix==="function")return zyraToggleCommentsFix(value);
};
const zyraOpenCommentsFix = window.openCommentsSheet;
window.openCommentsSheet = function(postId){
  if(typeof zyraOpenCommentsFix==="function")zyraOpenCommentsFix(postId);
  const input=document.getElementById("commentSheetInput");
  if(input){input.disabled=false;input.readOnly=false;setTimeout(()=>{if(document.getElementById("commentSheetBack")?.classList.contains("show"))input.focus()},180)}
  const id=Number(postId);
  if(id) socialRequest("/api/social/feed").then(r=>{
    const post=(r.posts||[]).find(p=>Number(p.id)===id);
    window.zyraCommentCache=window.zyraCommentCache||{};
    window.zyraCommentCache[id]=post?.comments||[];
    if(Number(activeCommentPostId)===id){activeCommentCache=post?.comments||[];renderCommentSheet()}
  }).catch(e=>console.warn("Comentários:",e.message));
};

/* Abrir uma conversa através de qualquer perfil e focar o campo SMS. */
const zyraOpenChatFix = window.openChat;
window.openChat = async function(id,name){
  id=Number(id);
  if(!Number.isSafeInteger(id)||id<=0){toast("Não foi possível identificar este perfil.");return}
  if(typeof zyraOpenChatFix!=="function"){toast("A função de mensagens não está disponível.");return}
  try{await zyraOpenChatFix(id,name);const field=document.getElementById("messageInput");if(field){field.disabled=false;field.readOnly=false;setTimeout(()=>field.focus(),220)};refreshMessageBadge()}
  catch(e){toast(e.message||"Não foi possível abrir a conversa.")}
};

/* Amigos visíveis na faixa de notas: toque abre SMS, não apenas o perfil. */
window.renderChatNotes = function(chats){
  const rail=document.getElementById("chatNotesRail");if(!rail)return;
  const note=localStorage.getItem(chatNoteKey())||"";
  const avatar=currentUser?.avatar||"";
  const face=avatar?`<img src="${avatar}" alt="">`:esc((currentUser?.name||"Z").slice(0,1).toUpperCase());
  rail.innerHTML=`<button class="note-person own-note" onclick="go('profile')"><span class="note-avatar-wrap"><span class="note-avatar">${face}</span><i onclick="event.stopPropagation();editMyChatNote()">＋</i>${note?`<span class="note-bubble">${esc(note)}</span>`:""}</span><b>A tua nota</b></button>`+
    (chats||[]).filter(c=>c.name).slice(0,20).map(c=>`<button class="note-person friend-note" onclick="openChat(${Number(c.id)},${jsString(c.name||"Conversa")})"><span class="note-avatar-wrap"><span class="note-avatar">${c.avatar?`<img src="${c.avatar}" alt="">`:esc((c.name||"Z").slice(0,1).toUpperCase())}</span></span><b>${esc(c.name||"Amigo")}</b></button>`).join("");
};

/* Perfil público: disponibiliza SMS mesmo antes de adicionar como amigo. */
const zyraViewProfileFix = window.viewUserProfile;
window.viewUserProfile = async function(id){
  const target=Number(id);
  const result=typeof zyraViewProfileFix==="function"?await zyraViewProfileFix(id):undefined;
  if(target>0 && target!==Number(currentUser?.id||0)){
    const actions=document.getElementById("publicActions");
    if(actions && !actions.querySelector(".zyra-profile-sms")){
      const name=document.getElementById("publicName")?.textContent||"Conversa";
      const btn=document.createElement("button");btn.type="button";btn.className="primary zyra-profile-sms";btn.textContent="✉ SMS";
      btn.addEventListener("click",()=>openChat(target,name));actions.appendChild(btn);
    }
  }
  return result;
};

/* Badge separado: soma apenas mensagens não lidas, não alertas gerais. */
async function refreshMessageBadge(){
  const badges=document.querySelectorAll("#messageTabBadge");
  if(!badges.length||!currentUser?.id)return;
  try{
    const r=await socialRequest("/api/social/chats");
    const total=(r.chats||[]).reduce((n,c)=>n+Math.max(0,Number(c.unread)||0),0);
    badges.forEach(badge=>{badge.textContent=total>99?"99+":String(total);badge.classList.toggle("wide",total>9);badge.style.display=total?"grid":"none"});
  }catch(e){console.warn("Contador SMS:",e.message)}
}
const zyraRefreshNotifFix=window.refreshNotificationBadges;
window.refreshNotificationBadges=async function(){if(typeof zyraRefreshNotifFix==="function")await zyraRefreshNotifFix();await refreshMessageBadge()};
const zyraLoadChatsFix=window.loadChats;
window.loadChats=async function(){if(typeof zyraLoadChatsFix==="function")await zyraLoadChatsFix();await refreshMessageBadge()};
</script>
</body></html>""")



# Ajuste visual final: ícone de fotografia (paisagem) e badge na barra inferior SMS.
HTML = HTML.replace(
    '<path d="M4 7.5h3l1.5-2h7l1.5 2h3A1.5 1.5 0 0 1 21.5 9v9A1.5 1.5 0 0 1 20 19.5H4A1.5 1.5 0 0 1 2.5 18V9A1.5 1.5 0 0 1 4 7.5Z"/><circle cx="12" cy="13" r="3.5"/>',
    '<rect x="3" y="4" width="18" height="16" rx="2.5"/><circle cx="8" cy="9" r="1.5"/><path d="m4 18 5-5 3 3 3-4 5 6"/>'
)
HTML = HTML.replace(
    '<button class="navbtn" onclick="go(\\\'messages\\\',this)" aria-label="Conversas"><svg',
    '<button class="navbtn" onclick="go(\\\'messages\\\',this)" aria-label="Conversas"><i class="notify" id="messageTabBadge" style="display:none"></i><svg'
)

# Badge SMS na barra inferior, junto ao ícone de conversas.
HTML = HTML.replace('aria-label="Conversas"><svg class="svgicon"', 'aria-label="Conversas"><i class="notify" id="messageTabBadge" style="display:none"></i><svg class="svgicon"', 1)

HTML = HTML.replace('placeholder="O que queres partilhar hoje?"', 'placeholder="O que queres criar hoje?"', 1)


# V5.23.3 — compositor limpo, abertura de SMS e notificações lidas.
HTML = re.sub(
    r'<div class="composer-tools">.*?</div>',
    '<div class="composer-tools"><button type="button" class="photoBtn" onclick="openPhotoComposer()" aria-label="Adicionar fotografia"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h3l2-2h6l2 2h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2Z"/><circle cx="12" cy="13" r="3.5"/></svg><span>Foto</span></button></div>',
    HTML, count=1, flags=re.S
)
HTML = HTML.replace('placeholder="O que queres criar hoje?"', 'placeholder="O que queres partilhar hoje?"', 1)
HTML = HTML.replace(
    "<button class=\"tab\" aria-label=\"Conversas\" data-screen=\"messages\" onclick=\"go('messages',this)\">",
    "<button class=\"tab\" aria-label=\"Conversas\" data-screen=\"messages\" onclick=\"go('messages',this)\"><i class=\"notify\" id=\"messageTabBadge\" style=\"display:none\"></i>",
    1
)
HTML = HTML.replace("</body></html>", r"""
<style>
.composer-tools{display:flex;align-items:center;flex:0 0 auto;margin:0}
.photoBtn{display:flex;align-items:center;justify-content:center;gap:8px;min-height:52px;padding:0 17px;border:0;border-radius:30px;background:linear-gradient(105deg,#861cff,#ed28c6);color:#fff;font-weight:800;font-size:17px;white-space:nowrap}
.photoBtn .svgicon{width:28px;height:28px;stroke-width:2.2}
.tab[aria-label="Conversas"]{position:relative}
#messageTabBadge{position:absolute;top:0;right:calc(50% - 25px);z-index:2}
@media(max-width:390px){.photoBtn{min-height:47px;padding:0 12px;font-size:15px;gap:6px}.photoBtn .svgicon{width:25px;height:25px}}
</style>
<script>
const zyraOpenChat5233 = window.openChat;
window.openChat = async function(id,name){
  const target=Number(id);
  if(!Number.isSafeInteger(target)||target<=0){toast("Perfil inválido para iniciar conversa.");return}
  if(typeof zyraOpenChat5233!=="function"){toast("A função de conversas não está disponível.");return}
  try{
    await zyraOpenChat5233.call(window,target,name);
    const thread=document.getElementById("chatThread"),list=document.getElementById("chatList");
    if(thread)thread.style.display="block";if(list)list.style.display="none";
    const input=document.getElementById("messageInput");
    if(input){input.disabled=false;input.readOnly=false;setTimeout(()=>input.focus(),250)}
    await refreshMessageBadge();
  }catch(e){toast(e.message||"Não foi possível abrir a conversa.")}
};

const zyraViewProfile5233 = window.viewUserProfile;
window.viewUserProfile = async function(id){
  const result=typeof zyraViewProfile5233==="function"?await zyraViewProfile5233.call(window,id):undefined;
  const target=Number(id),own=Number(currentUser?.id||0),actions=document.getElementById("publicActions");
  if(actions&&target>0&&target!==own&&!actions.querySelector(".zyra-start-sms")){
    const name=document.getElementById("publicName")?.textContent||"Conversa";
    const btn=document.createElement("button");btn.type="button";btn.className="primary zyra-start-sms";btn.textContent="✉ Enviar SMS";
    btn.addEventListener("click",()=>openChat(target,name));actions.appendChild(btn);
  }
  return result;
};

async function refreshMessageBadge(){
  const badge=document.getElementById("messageTabBadge");
  if(!badge||!currentUser?.id)return;
  try{
    const r=await socialRequest("/api/social/chats");
    const total=(r.chats||[]).reduce((sum,c)=>sum+Math.max(0,Number(c.unread)||0),0);
    badge.textContent=total>99?"99+":String(total);
    badge.classList.toggle("wide",total>9);badge.style.display=total?"grid":"none";
  }catch(e){console.warn("Badge SMS:",e.message)}
}
const zyraRefreshMessages5233=window.refreshMessages||refreshMessages;
window.refreshMessages=async function(silent=false){
  const result=await zyraRefreshMessages5233.call(window,silent);
  await refreshMessageBadge();return result;
};
const zyraLoadChats5233=window.loadChats;
window.loadChats=async function(){
  const result=await zyraLoadChats5233.call(window);
  await refreshMessageBadge();return result;
};

window.loadNotifications=async function(){
  const list=document.getElementById("notificationList");
  try{
    let r=await socialRequest("/api/social/notifications");
    if(Number(r.unread||0)>0){
      await socialRequest("/api/social/notifications/read","POST",{all:true});
      r=await socialRequest("/api/social/notifications");
    }
    if(list){
      list.innerHTML=(r.notifications||[]).length?(r.notifications||[]).map(n=>
        `<button class="notification-item ${n.read_at?"":"unread"}" onclick="openNotification(${Number(n.id)},${Number(n.actor_id||0)},${JSON.stringify(n.kind||"")})">${n.actor_avatar?`<span class="notification-icon notification-avatar"><img src="${n.actor_avatar}" alt=""></span>`:`<span class="notification-icon">${n.kind==="friend_request"?"👥":n.kind==="friend_accepted"?"🤝":n.kind==="message"?"💬":n.kind==="comment"?"🗨️":"❤️"}</span>`}<span class="notification-copy"><b>${esc(n.actor_name||"ZYRA")}</b><p>${esc(n.preview||n.body||"")}</p><small>${esc(n.time_label||"")}</small></span>${n.read_at?"":'<i class="notification-dot"></i>'}</button>`
      ).join(""):'<div class="empty">Ainda não tens notificações. Quando alguém interagir contigo, vais encontrar o aviso aqui.</div>';
    }
    await refreshNotificationBadges();
  }catch(e){if(list)list.innerHTML=`<div class="empty">${esc(e.message)}</div>`}
};
window.openNotification=async function(id,actorId,kind){
  try{
    await socialRequest("/api/social/notifications/read","POST",{id:Number(id)});
    await refreshNotificationBadges();
    if(kind==="friend_request")go("friends");
    else if(kind==="message"&&Number(actorId)>0)await openChat(Number(actorId));
    else if(Number(actorId)>0)await viewUserProfile(Number(actorId));
    await window.loadNotifications();
  }catch(e){toast(e.message||"Não foi possível abrir a notificação.")}
};
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="visible"){refreshMessageBadge();refreshNotificationBadges()}});
</script>
</body></html>""")


# ============================================================
# ZYRA V5.23.4 — correções incrementais sobre a V5.23.3
# Preserva autenticação, APIs existentes, permissões e SQLite.
# ============================================================

# Atualiza apenas a identificação visual da versão.
HTML = HTML.replace("<title>ZYRA — V5.22</title>", "<title>ZYRA — V5.23.4</title>")
HTML = HTML.replace("A publicação de vídeo ainda precisa de armazenamento e servidor.", "Escolhe um vídeo para publicar um Loop na tua comunidade.")
HTML = HTML.replace("ZYRA V5.23 iniciada com base de dados SQLite!", "ZYRA V5.23.4 iniciada com a base de dados SQLite existente!")

# O compositor compacto mantém o campo de texto e apresenta a câmara como ação única.
HTML = re.sub(
    r'<div class="composer-tools">.*?</div>',
    '<div class="composer-tools"><button type="button" class="photoBtn zyra-camera-only" onclick="openCreate()" aria-label="Abrir opções de criação" title="Criar"><svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2.5"/><circle cx="8" cy="9" r="1.5"/><path d="m4 18 5-5 3 3 3-4 5 6"/></svg></button></div>',
    HTML, count=1, flags=re.S
)

# Adiciona a captura de fotografia como sugestão para dispositivos Android,
# mantendo o seletor de ficheiros já utilizado pelo compositor.
HTML = HTML.replace(
    'id="postFile" type="file" accept="image/*" class="field"',
    'id="postFile" type="file" accept="image/*" capture="environment" class="field"'
)
HTML = HTML.replace(
    'id="loopFileInput" type="file" accept="video/mp4,video/webm,video/quicktime" hidden',
    'id="loopFileInput" type="file" accept="video/mp4,video/webm,video/quicktime" capture="environment" hidden'
)

# Corrige a ação de criação de Loop na secção Loops: utiliza o seletor e o
# endpoint já existentes em vez de apresentar uma mensagem de indisponibilidade.
HTML = HTML.replace(
    'onclick="toast(\\\'Upload de vídeos ainda não configurado.\\\')">＋ Criar Loop',
    'onclick="openLoopFromCreate()">＋ Criar Loop'
)
HTML = HTML.replace(
    'onclick="toast(\'Upload de vídeos ainda não configurado.\')">＋ Criar Loop',
    'onclick="openLoopFromCreate()">＋ Criar Loop'
)

# Dá nomes únicos aos dois indicadores SMS (separador superior e navegação inferior).
HTML = HTML.replace('id="messageTabBadge"', 'id="messageTabBadgeTop"', 1)
HTML = HTML.replace('id="messageTabBadge"', 'id="messageTabBadgeBottom"', 1)

HTML = HTML.replace("</body></html>", r"""
<style>
/* V5.23.4 — compositor compacto e coerente em ecrãs Android */
.composer-expanded{
  align-items:center!important;gap:8px!important;padding:8px 10px!important;
  border-radius:19px!important;margin-bottom:12px!important
}
.composer-expanded .avatar{
  width:40px!important;height:40px!important;flex:0 0 40px!important
}
.composer-expanded .composer-main{
  display:flex!important;align-items:center!important;gap:7px!important;min-width:0!important
}
.composer-expanded #quickPostText{
  height:43px!important;min-height:43px!important;width:100%!important;
  padding:0 15px!important;font-size:14px!important;border-radius:24px!important;
  background:linear-gradient(110deg,#251433,#302039)!important;
  border:1px solid #74408f!important
}
.composer-expanded .composer-tools{margin:0!important;flex:0 0 auto!important}
.composer-expanded .photoBtn.zyra-camera-only{
  width:43px!important;height:43px!important;min-height:43px!important;
  min-width:43px!important;padding:0!important;border-radius:15px!important;
  display:grid!important;place-items:center!important
}
.composer-expanded .photoBtn.zyra-camera-only .svgicon{
  width:23px!important;height:23px!important
}
.zyra-camera-only span{display:none!important}
@media(max-width:390px){
  .composer-expanded{gap:6px!important;padding:7px!important}
  .composer-expanded .avatar{width:37px!important;height:37px!important;flex-basis:37px!important}
  .composer-expanded #quickPostText{height:41px!important;min-height:41px!important;padding:0 12px!important;font-size:13px!important}
  .composer-expanded .photoBtn.zyra-camera-only{width:41px!important;height:41px!important;min-width:41px!important;min-height:41px!important}
}

/* Reações: só ícones; a lógica e os totais continuam intactos. */
.zyra-post-actions .zyra-action-label{display:none!important}
.zyra-post-actions>button{gap:0!important}
.zyra-post-actions .zyra-action-icon{margin:0!important}

/* Chat: a caixa de escrita permanece visível e utilizável com o teclado Android. */
#chatThread[style*="display: block"]{
  display:flex!important;flex-direction:column!important;min-height:0!important
}
#chatThread .chatHead{flex:0 0 auto}
#chatThread .messageList{
  flex:1 1 auto!important;height:calc(100dvh - 275px)!important;
  min-height:170px!important;max-height:none!important;overscroll-behavior:contain
}
#chatThread .sendMessage{
  position:sticky!important;bottom:0!important;z-index:5!important;
  flex:0 0 auto!important;padding-bottom:calc(9px + env(safe-area-inset-bottom))!important
}
#chatThread #messageInput{
  display:block!important;visibility:visible!important;opacity:1!important;
  pointer-events:auto!important;min-width:0!important;flex:1 1 auto!important;
  -webkit-user-select:text!important;user-select:text!important
}
#chatThread .sendMessage button{flex:0 0 auto}
#chatThread .messageImagePreview{overflow-wrap:anywhere}
@media(max-width:390px){
  #chatThread .sendMessage{gap:5px!important;padding-left:6px!important;padding-right:6px!important}
  #chatThread .sendMessage .field{font-size:14px!important}
  #chatThread .sendMessage .attachMessage{min-width:36px!important;width:36px!important}
  #chatThread .sendMessage .primary{min-width:40px!important;width:40px!important}
}

/* Foto: seleção explícita entre câmara e galeria Android. */
#zyraPhotoSources{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0 12px}
#zyraPhotoSources button{min-height:42px;border:1px solid #653080;border-radius:13px;background:#2a1838;color:#fff;font-weight:700}
body.zyra-light #zyraPhotoSources button{background:#f3e9f9;color:#281a32;border-color:#dfc5ed}
/* Menu de criação: opções discretas, exibidas apenas após tocar na câmara. */
#createChoiceModal .create-choice-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}
#createChoiceModal .create-choice{
  min-width:0;min-height:104px;padding:13px 7px;border:1px solid #653080;
  border-radius:17px;background:linear-gradient(145deg,#291638,#180e23);
  color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9px
}
#createChoiceModal .create-choice span{font-size:27px}
#createChoiceModal .create-choice b{font-size:12px;text-align:center}
body.zyra-light #createChoiceModal .create-choice{
  background:linear-gradient(145deg,#fff,#f4eafa);color:#281a32;border-color:#dfc5ed
}
@media(max-width:350px){
  #createChoiceModal .create-choice-grid{gap:5px}
  #createChoiceModal .create-choice{min-height:94px;padding:9px 4px}
  #createChoiceModal .create-choice b{font-size:11px}
}
</style>
<script>
/* Menu de criação: Foto, Loops e Vídeo, sem duplicar APIs. */
(function(){
  const modal=document.getElementById("createChoiceModal");
  if(modal){
    const grid=modal.querySelector(".create-choice-grid");
    if(grid){
      grid.innerHTML=
        '<button type="button" class="create-choice" onclick="openPhotoComposer()"><span>▧</span><b>Foto</b></button>'+
        '<button type="button" class="create-choice" onclick="closeModal(&quot;createChoiceModal&quot;);go(&quot;loops&quot;)"><span>▶</span><b>Loops</b></button>'+
        '<button type="button" class="create-choice" onclick="openZYRAVideoPicker()"><span>▣</span><b>Vídeo</b></button>';
    }
  }
})();
function openZYRAVideoPicker(){
  closeModal("createChoiceModal");
  const input=document.getElementById("loopFileInput");
  if(input){input.click();return}
  toast("O seletor de vídeo não está disponível nesta página.");
}

/* Foto: abre o compositor existente e permite escolher câmara ou galeria. */
window.openPhotoComposer=function(){
  closeModal("createChoiceModal");
  const modal=document.getElementById("createModal");
  const file=document.getElementById("postFile");
  if(!modal||!file){toast("O compositor de fotografias não está disponível.");return}
  let sources=document.getElementById("zyraPhotoSources");
  if(!sources){
    sources=document.createElement("div");
    sources.id="zyraPhotoSources";
    sources.innerHTML='<button type="button" id="zyraUseCamera">▣ Tirar fotografia</button><button type="button" id="zyraUseGallery">▧ Escolher da galeria</button><input id="zyraCameraFile" type="file" accept="image/*" capture="environment" hidden><input id="zyraGalleryFile" type="file" accept="image/*" hidden><div id="zyraPhotoChoiceName" class="small" style="grid-column:1/-1"></div>';
    file.parentNode.insertBefore(sources,file);
    document.getElementById("zyraUseCamera").addEventListener("click",()=>document.getElementById("zyraCameraFile").click());
    document.getElementById("zyraUseGallery").addEventListener("click",()=>document.getElementById("zyraGalleryFile").click());
    ["zyraCameraFile","zyraGalleryFile"].forEach(id=>{
      document.getElementById(id).addEventListener("change",event=>{
        const selected=event.target.files&&event.target.files[0];
        if(selected){
          window.zyraSelectedPostFile=selected;
          document.getElementById("zyraPhotoChoiceName").textContent="Selecionada: "+selected.name;
        }
      });
    });
  }
  modal.classList.add("show");
};
window.publish=async function(){
  const text=document.getElementById("postText").value.trim();
  const file=window.zyraSelectedPostFile||document.getElementById("postFile").files?.[0]||null;
  if(!text&&!file){toast("Escreve algo ou escolhe uma imagem.");return}
  try{
    const image=file?await fileData(file):"";
    await socialRequest("/api/social/posts","POST",{text,image});
    document.getElementById("postText").value="";
    document.getElementById("postFile").value="";
    ["zyraCameraFile","zyraGalleryFile"].forEach(id=>{const el=document.getElementById(id);if(el)el.value=""});
    window.zyraSelectedPostFile=null;
    const name=document.getElementById("zyraPhotoChoiceName");if(name)name.textContent="";
    closeModal("createModal");go("home");await loadSocialFeed(true);
    toast("Publicação partilhada com a comunidade ZYRA.");
  }catch(error){toast(error.message||"Não foi possível publicar a fotografia.")}
};

/* SMS V5.23.4:
   confirma a amizade antes de abrir o chat. A regra de permissões do servidor
   mantém-se; o utilizador recebe agora uma explicação em vez de uma janela vazia. */
const zyraOpenChatCore5234=window.openChat;
window.openChat=async function(userId,displayName){
  const target=Number(userId);
  const own=Number(currentUser?.id||0);
  if(!Number.isSafeInteger(target)||target<=0||target===own){
    toast("Não foi possível identificar esta conversa.");
    return;
  }
  if(typeof zyraOpenChatCore5234!=="function"){
    toast("A função de conversas não está disponível.");
    return;
  }
  try{
    const profileResult=await socialRequest("/api/social/profile?id="+encodeURIComponent(target));
    const profile=profileResult.profile||{};
    if(!profile.is_friend){
      toast("As mensagens privadas estão disponíveis entre amigos. Envia ou aceita primeiro o pedido de amizade.");
      return;
    }
    window.activeChatId=target;
    activeChatId=target;
    go("messages",document.querySelector('.navbtn[aria-label="Conversas"]')||
      document.querySelector('.tab[aria-label="Conversas"]'));
    const list=document.getElementById("chatList");
    const thread=document.getElementById("chatThread");
    if(list)list.style.display="none";
    if(thread)thread.style.display="block";
    const title=document.getElementById("chatTitle");
    if(title)title.textContent=profile.name||displayName||"Conversa";
    const avatar=document.getElementById("chatAvatar");
    if(avatar){
      if(profile.avatar)avatar.innerHTML='<img class="chatAvatarPhoto" alt="" src="'+profile.avatar+'">';
      else avatar.textContent=(profile.name||displayName||"Z").slice(0,1).toUpperCase();
    }
    if(window.chatRefreshTimer)clearInterval(window.chatRefreshTimer);
    await window.refreshMessages(false);
    if(typeof window.refreshChatPresence==="function")await window.refreshChatPresence();
    window.chatRefreshTimer=setInterval(()=>{
      if(window.activeChatId&&document.visibilityState==="visible"){
        window.refreshMessages(true);
        if(typeof window.refreshChatPresence==="function")window.refreshChatPresence();
      }
    },4000);
    await refreshMessageBadge();
    const input=document.getElementById("messageInput");
    if(input){
      input.disabled=false;input.readOnly=false;
      setTimeout(()=>{
        if(!document.getElementById("chatThread")?.matches('[style*="display: block"]'))return;
        input.focus({preventScroll:true});
      },300);
    }
  }catch(error){
    toast(error.message||"Não foi possível abrir esta conversa.");
  }
};

/* Atualização explícita do histórico sem fechar a conversa por erros transitórios. */
window.refreshMessages=async function(silent=false){
  const target=Number(window.activeChatId||0);
  if(!target)return;
  try{
    const result=await socialRequest("/api/social/messages?user_id="+encodeURIComponent(target));
    const title=document.getElementById("chatTitle");
    if(title)title.textContent=result.user?.name||title.textContent||"Conversa";
    const list=document.getElementById("messageList");
    if(list){
      list.innerHTML=(result.messages||[]).length?(result.messages||[]).map(message=>
        '<div class="bubble '+(message.mine?'mine':'')+'">'+
        (message.image?'<img class="message-photo" src="'+message.image+'" alt="Fotografia enviada">':'')+
        (message.body?'<div>'+esc(message.body)+'</div>':'')+
        '<small>'+esc(message.time||'')+'</small>'+
        (message.mine?'<span class="message-status">'+(message.read_at?'Visualizada':'Enviada')+'</span>':'')+
        '</div>'
      ).join(""):'<div class="empty">Esta conversa começou agora. Envia a primeira mensagem!</div>';
      list.scrollTop=list.scrollHeight;
    }
    if(!silent&&typeof window.loadChats==="function")await window.loadChats();
    await refreshMessageBadge();
    return result;
  }catch(error){
    if(!silent){
      const list=document.getElementById("messageList");
      if(list)list.innerHTML='<div class="empty">'+esc(error.message||"Não foi possível carregar as mensagens.")+'</div>';
      toast(error.message||"Não foi possível atualizar as mensagens.");
    }
    throw error;
  }
};

/* Envio com estado de carregamento limitado ao botão; o input volta a ficar ativo. */
window.sendDirectMessage=async function(){
  const input=document.getElementById("messageInput");
  const fileInput=document.getElementById("messageImage");
  const button=document.querySelector("#chatThread .sendMessage button.primary");
  const target=Number(window.activeChatId||0);
  if(!input||!target){toast("Abre primeiro uma conversa.");return}
  const body=input.value.trim();
  const file=fileInput?.files?.[0]||null;
  if(!body&&!file){input.focus();return}
  input.disabled=true;
  if(button)button.disabled=true;
  try{
    const image=file?await fileData(file):"";
    await socialRequest("/api/social/messages","POST",{user_id:target,text:body,image});
    input.value="";
    if(fileInput)fileInput.value="";
    const preview=document.getElementById("messageImagePreview");
    if(preview)preview.textContent="";
    await window.refreshMessages(false);
    if(typeof window.loadChats==="function")await window.loadChats();
    await refreshMessageBadge();
  }catch(error){
    toast(error.message||"Não foi possível enviar a mensagem.");
  }finally{
    input.disabled=false;
    if(button)button.disabled=false;
    input.focus({preventScroll:true});
  }
};

/* Badge SMS independente do contador de notificações gerais. */
window.refreshMessageBadge=async function(){
  const badges=document.querySelectorAll('[id^="messageTabBadge"]');
  if(!badges.length||!currentUser?.id)return;
  try{
    const result=await socialRequest("/api/social/chats");
    const total=(result.chats||[]).reduce((sum,chat)=>sum+Math.max(0,Number(chat.unread)||0),0);
    badges.forEach(badge=>{
      badge.textContent=total>99?"99+":String(total);
      badge.classList.toggle("wide",total>9);
      badge.style.display=total?"grid":"none";
    });
  }catch(error){console.warn("Contador SMS:",error.message)}
};

/* Comentários: abre a folha do post certo e atualiza o conteúdo sem apagar o histórico. */
const zyraOpenCommentSheetCore5234=window.openCommentsSheet;
window.openCommentsSheet=function(postId){
  const id=Number(postId);
  if(!Number.isSafeInteger(id)||id<=0)return;
  if(typeof zyraOpenCommentSheetCore5234==="function")zyraOpenCommentSheetCore5234(id);
  const input=document.getElementById("commentSheetInput");
  if(input){
    input.disabled=false;input.readOnly=false;
    setTimeout(()=>{if(document.getElementById("commentSheetBack")?.classList.contains("show"))input.focus({preventScroll:true})},220);
  }
  if(typeof window.refreshSheetComments==="function")window.refreshSheetComments().catch(e=>console.warn("Comentários:",e.message));
};

/* Notificações: visitar a lista não marca tudo como lido.
   Apenas abrir uma notificação ou usar explicitamente "Marcar tudo" altera o estado. */
window.loadNotifications=async function(){
  const list=document.getElementById("notificationList");
  try{
    const result=await socialRequest("/api/social/notifications");
    const notifications=result.notifications||[];
    if(list){
      list.innerHTML=notifications.length?notifications.map(n=>
        '<button class="notification-item '+(n.read_at?'':'unread')+'" onclick="openNotification('+Number(n.id)+','+Number(n.actor_id||0)+','+jsString(n.kind||'')+')">'+
        (n.actor_avatar?'<span class="notification-icon notification-avatar"><img src="'+n.actor_avatar+'" alt=""></span>':
          '<span class="notification-icon">'+(n.kind==="friend_request"?"👥":n.kind==="friend_accepted"?"🤝":n.kind==="message"?"💬":n.kind==="comment"?"🗨️":"❤️")+'</span>')+
        '<span class="notification-copy"><b>'+esc(n.actor_name||"ZYRA")+'</b><p>'+esc(n.preview||n.body||"")+'</p><small>'+esc(n.time_label||"")+'</small></span>'+
        (n.read_at?'':'<i class="notification-dot"></i>')+'</button>'
      ).join(""):'<div class="empty">Ainda não tens notificações. Quando alguém interagir contigo, vais encontrar o aviso aqui.</div>';
    }
    await refreshNotificationBadges();
  }catch(error){
    if(list)list.innerHTML='<div class="empty">'+esc(error.message||"Não foi possível carregar as notificações.")+'</div>';
  }
};
window.openNotification=async function(id,actorId,kind){
  try{
    await socialRequest("/api/social/notifications/read","POST",{id:Number(id)});
    await refreshNotificationBadges();
    if(kind==="friend_request")go("friends");
    else if(kind==="message"&&Number(actorId)>0)await window.openChat(Number(actorId));
    else if(Number(actorId)>0)await window.viewUserProfile(Number(actorId));
    await window.loadNotifications();
  }catch(error){
    toast(error.message||"Não foi possível abrir a notificação.");
  }
};
document.addEventListener("visibilitychange",()=>{
  if(document.visibilityState==="visible"){
    refreshMessageBadge();
    refreshNotificationBadges();
  }
});
</script>
</body></html>""")


# ============================================================
# ZYRA V5.23.6 — menu de criação e estabilização de SMS/perfis
# Alterações incrementais: preserva APIs, autenticação e SQLite.
# ============================================================

# Identificação da versão no documento servido.
HTML = re.sub(r'<title>ZYRA — V[0-9.]+</title>', '<title>ZYRA — V5.23.5</title>', HTML, count=1)

HTML = HTML.replace("</body></html>", r"""
<style>
/* V5.23.5 — menu de criação com apenas duas ações principais. */
#createChoiceModal .modal{width:min(100%,680px);background:linear-gradient(150deg,#190d27,#100817);border-color:#63317e}
#createChoiceModal .create-choice-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:15px 0 5px}
#createChoiceModal .create-choice{
  min-width:0;min-height:164px;padding:17px 12px;border:1px solid #63317e;
  border-radius:22px;background:linear-gradient(145deg,#281438,#170d22);
  color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;
  gap:10px;text-align:center;box-shadow:0 7px 18px #0004;transition:transform .15s,border-color .15s
}
#createChoiceModal .create-choice:active{transform:scale(.98);border-color:#bd62ed}
#createChoiceModal .create-choice .create-choice-icon{font-size:43px;line-height:1.1;filter:drop-shadow(0 0 10px #b34cff66)}
#createChoiceModal .create-choice b{font-size:16px;line-height:1.2}
#createChoiceModal .create-choice small{max-width:220px;color:#c9b4d8;font-size:12px;line-height:1.4;font-weight:450}
#createChoiceModal .modalactions{margin-top:14px}
#createChoiceModal .modalactions button{min-height:45px;border:1px solid #59316f;background:#24132f;color:#f5eaff}
body.zyra-light #createChoiceModal .modal{background:#fff;color:#24152f;border-color:#dfc9eb}
body.zyra-light #createChoiceModal .create-choice{background:linear-gradient(145deg,#fff,#f1e6f8);color:#281a32;border-color:#d9bde9}
body.zyra-light #createChoiceModal .create-choice small{color:#715d80}
body.zyra-light #createChoiceModal .modalactions button{background:#f3eaf8;color:#281a32;border-color:#dfc9eb}
@media(max-width:350px){
  #createChoiceModal .create-choice-grid{gap:7px}
  #createChoiceModal .create-choice{min-height:145px;padding:12px 7px;border-radius:17px}
  #createChoiceModal .create-choice .create-choice-icon{font-size:36px}
  #createChoiceModal .create-choice b{font-size:14px}
  #createChoiceModal .create-choice small{font-size:11px}
}

/* A fotografia e o nome no cabeçalho SMS são controlos de navegação. */
#chatAvatar{cursor:pointer;outline-offset:3px}
#chatTitle{cursor:pointer;text-align:left;background:transparent;border:0;color:inherit;padding:0;font:inherit;font-weight:750}
#chatTitle:focus-visible,#chatAvatar:focus-visible{outline:2px solid #d65aff;outline-offset:3px}
#chatThread .chatHead .chat-person{min-width:0}
#chatThread .chatHead .chat-person-meta{min-width:0}
#chatThread .chatHead .chat-person-meta #chatTitle{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#chatLoadStatus{padding:7px 12px;color:#cbb8d9;font-size:12px;text-align:center}
body.zyra-light #chatLoadStatus{color:#715d80}
</style>
<script>
/* O compositor anterior permanece intacto; substitui-se apenas a apresentação
   das opções antigas de criação por dois cartões com descrições. */
(function(){
  const modal=document.getElementById("createChoiceModal");
  const grid=modal?.querySelector(".create-choice-grid");
  if(!grid)return;
  grid.innerHTML=
    '<button type="button" class="create-choice" onclick="openPhotoComposer()">'+
      '<span class="create-choice-icon" aria-hidden="true">📸</span>'+ 
      '<b>Foto / publicação</b><small>Partilha uma imagem e uma mensagem</small>'+ 
    '</button>'+ 
    '<button type="button" class="create-choice" onclick="openLoopFromCreate()">'+
      '<span class="create-choice-icon" aria-hidden="true">▶️</span>'+ 
      '<b>Loop / vídeo</b><small>Publica um vídeo curto</small>'+ 
    '</button>';
})();

/* Estado SMS: usa a variável lexical original e mantém window.* sincronizado.
   Isto evita dois activeChatId e dois temporizadores independentes. */
let zyra5235OpenSequence=0;
let zyra5235RefreshInFlight=new Map();
let zyra5235ProfileReturn={screen:"friends",chatId:null};

function zyra5235SetActiveChat(id){
  const value=Number(id||0);
  activeChatId=value>0?value:null;
  window.activeChatId=activeChatId;
}
function zyra5235StopChatTimer(){
  if(chatRefreshTimer){clearInterval(chatRefreshTimer);chatRefreshTimer=null;}
  if(window.chatRefreshTimer){clearInterval(window.chatRefreshTimer);window.chatRefreshTimer=null;}
}
function zyra5235BindProfileLinks(){
  const thread=document.getElementById("chatThread");
  const head=thread?.querySelector(".chatHead");
  if(thread&&head&&!document.getElementById("chatLoadStatus")){
    const status=document.createElement("div");status.id="chatLoadStatus";status.setAttribute("role","status");
    head.insertAdjacentElement("afterend",status);
  }
  const avatar=document.getElementById("chatAvatar");
  const title=document.getElementById("chatTitle");
  [avatar,title].forEach(el=>{
    if(!el)return;
    el.setAttribute("role","button");
    el.setAttribute("tabindex","0");
    el.setAttribute("aria-label","Abrir perfil do amigo desta conversa");
    el.onclick=()=>window.openActiveChatProfile();
    el.onkeydown=event=>{
      if(event.key==="Enter"||event.key===" "){
        event.preventDefault();window.openActiveChatProfile();
      }
    };
  });
}
window.openActiveChatProfile=async function(){
  const target=Number(activeChatId||0);
  const own=Number(currentUser?.id||0);
  if(!Number.isSafeInteger(target)||target<=0||target===own){
    toast("Não foi possível identificar o perfil deste amigo.");return;
  }
  await window.viewUserProfile(target);
};

/* Abre apenas conversas permitidas pelo servidor e mantém o chat aberto
   mesmo quando uma atualização isolada falha. */
window.openChat=async function(userId,displayName){
  const target=Number(userId);
  const own=Number(currentUser?.id||0);
  if(!Number.isSafeInteger(target)||target<=0||target===own){
    toast("Não foi possível identificar esta conversa.");return;
  }
  const sequence=++zyra5235OpenSequence;
  try{
    const profileResult=await socialRequest("/api/social/profile?id="+encodeURIComponent(target));
    if(sequence!==zyra5235OpenSequence)return;
    const profile=profileResult.profile||{};
    if(!profile.is_friend){
      toast("As mensagens privadas estão disponíveis apenas entre amigos. Envia ou aceita primeiro o pedido de amizade.");
      return;
    }
    zyra5235StopChatTimer();
    zyra5235SetActiveChat(target);
    go("messages");
    const list=document.getElementById("chatList");
    const thread=document.getElementById("chatThread");
    if(list)list.style.display="none";
    if(thread)thread.style.display="block";
    const title=document.getElementById("chatTitle");
    if(title)title.textContent=profile.name||displayName||"Conversa";
    const avatar=document.getElementById("chatAvatar");
    if(avatar){
      if(profile.avatar)avatar.innerHTML='<img class="chatAvatarPhoto" alt="" src="'+profile.avatar+'">';
      else avatar.textContent=(profile.name||displayName||"Z").slice(0,1).toUpperCase();
    }
    zyra5235BindProfileLinks();
    const status=document.getElementById("chatLoadStatus");if(status)status.textContent="";
    await window.refreshMessages(false);
    if(sequence!==zyra5235OpenSequence||Number(activeChatId)!==target)return;
    if(typeof window.refreshChatPresence==="function")await window.refreshChatPresence();
    zyra5235BindProfileLinks();
    chatRefreshTimer=setInterval(()=>{
      if(Number(activeChatId)!==target||document.visibilityState!=="visible")return;
      window.refreshMessages(true).catch(error=>console.warn("Atualização SMS:",error.message));
      if(typeof window.refreshChatPresence==="function")window.refreshChatPresence();
    },5000);
    window.chatRefreshTimer=chatRefreshTimer;
    await refreshMessageBadge();
  }catch(error){
    if(sequence===zyra5235OpenSequence){
      toast(error.message||"Não foi possível abrir esta conversa. Tenta novamente.");
    }
  }
};

/* Atualiza o histórico sem fechar a conversa nem apagar mensagens já mostradas
   quando a rede falha temporariamente. Impede respostas fora de ordem. */
window.refreshMessages=async function(silent=false){
  const target=Number(activeChatId||0);
  if(!target)return null;
  if(zyra5235RefreshInFlight.has(target))return await zyra5235RefreshInFlight.get(target);
  const refreshPromise=(async()=>{
  try{
    const result=await socialRequest("/api/social/messages?user_id="+encodeURIComponent(target));
    if(Number(activeChatId)!==target)return null;
    const title=document.getElementById("chatTitle");
    if(title&&result.user?.name)title.textContent=result.user.name;
    const list=document.getElementById("messageList");
    if(list){
      const messages=result.messages||[];
      list.innerHTML=messages.length?messages.map(message=>
        '<div class="bubble '+(message.mine?'mine':'')+'">'+
        (message.image?'<img class="message-photo" src="'+message.image+'" alt="Fotografia enviada">':'')+
        (message.body?'<div>'+esc(message.body)+'</div>':'')+
        '<small>'+esc(message.time||'')+'</small>'+
        (message.mine?'<span class="message-status">'+(message.read_at?'Visualizada':'Enviada')+'</span>':'')+
        '</div>'
      ).join(""):'<div class="empty">Esta conversa começou agora. Envia a primeira mensagem!</div>';
      list.scrollTop=list.scrollHeight;
    }
    const status=document.getElementById("chatLoadStatus");if(status)status.textContent="";
    if(!silent&&typeof window.loadChats==="function")await window.loadChats();
    await refreshMessageBadge();
    return result;
  }catch(error){
    console.warn("Não foi possível atualizar o histórico SMS:",error.message);
    const status=document.getElementById("chatLoadStatus");
    if(status)status.textContent="Sem ligação momentânea. As mensagens anteriores foram mantidas; vamos tentar novamente.";
    const list=document.getElementById("messageList");
    if(!silent&&list&&!list.children.length){
      list.innerHTML='<div class="empty">Não foi possível carregar esta conversa agora. Verifica a ligação e tenta atualizar novamente.</div>';
    }
    if(!silent)toast(error.message||"Não foi possível carregar as mensagens. A conversa continua aberta.");
    return null;
  }
  })();
  zyra5235RefreshInFlight.set(target,refreshPromise);
  try{return await refreshPromise;}
  finally{if(zyra5235RefreshInFlight.get(target)===refreshPromise)zyra5235RefreshInFlight.delete(target);}
};

/* Envio mantém o destino da conversa capturado e não apaga texto de outro chat. */
window.sendDirectMessage=async function(){
  const target=Number(activeChatId||0);
  const input=document.getElementById("messageInput");
  const fileInput=document.getElementById("messageImage");
  const button=document.querySelector("#chatThread .sendMessage button.primary");
  if(!target||!input){toast("Abre primeiro uma conversa.");return;}
  const body=input.value.trim();
  const file=fileInput?.files?.[0]||null;
  if(!body&&!file){input.focus();return;}
  input.disabled=true;if(button)button.disabled=true;
  try{
    const image=file?await fileData(file):"";
    await socialRequest("/api/social/messages","POST",{user_id:target,text:body,image});
    if(Number(activeChatId)===target){
      input.value="";if(fileInput)fileInput.value="";
      const preview=document.getElementById("messageImagePreview");if(preview)preview.textContent="";
      await window.refreshMessages(false);
      if(typeof window.loadChats==="function")await window.loadChats();
      await refreshMessageBadge();
    }
  }catch(error){toast(error.message||"Não foi possível enviar a mensagem. O texto continua disponível para tentar novamente.");}
  finally{input.disabled=false;if(button)button.disabled=false;if(Number(activeChatId)===target)input.focus({preventScroll:true});}
};

/* Fechar/voltar limpa o mesmo temporizador usado pelo carregamento e invalida
   respostas atrasadas de uma conversa que já não está aberta. */
window.closeChat=function(){
  ++zyra5235OpenSequence;
  zyra5235StopChatTimer();
  zyra5235SetActiveChat(null);
  const thread=document.getElementById("chatThread");
  const list=document.getElementById("chatList");
  if(thread)thread.style.display="none";
  if(list)list.style.display="block";
  const status=document.getElementById("chatLoadStatus");if(status)status.textContent="";
  if(typeof window.loadChats==="function")window.loadChats();
  refreshMessageBadge();
};

/* Perfis abertos a partir de uma conversa regressam à mesma conversa. */
const zyra5235ViewProfileCore=window.viewUserProfile;
window.viewUserProfile=async function(userId){
  const target=Number(userId||0);
  const own=Number(currentUser?.id||0);
  if(!Number.isSafeInteger(target)||target<=0){toast("Perfil inválido.");return;}
  if(target===own){zyra5235ProfileReturn={screen:"profile",chatId:null};go("profile");return;}
  const thread=document.getElementById("chatThread");
  const fromChat=!!(activeChatId&&document.getElementById("messages")?.classList.contains("active")&&thread&&thread.style.display!=="none");
  zyra5235ProfileReturn=fromChat?{screen:"messages",chatId:Number(activeChatId)}:{screen:"friends",chatId:null};
  if(typeof zyra5235ViewProfileCore!=="function"){toast("Não foi possível abrir este perfil.");return;}
  try{
    await zyra5235ViewProfileCore(target);
    if(Number(window.zyraViewedProfileId||target)!==target)return;
    const back=document.querySelector("#publicProfile > button.miniAction");
    if(back){back.textContent=fromChat?"← Voltar à conversa":"← Voltar";back.onclick=()=>window.returnFromPublicProfile();}
  }catch(error){toast(error.message||"Não foi possível abrir este perfil.");}
};
window.returnFromPublicProfile=function(){
  const saved=zyra5235ProfileReturn||{screen:"friends",chatId:null};
  if(saved.screen==="messages"&&saved.chatId&&Number(activeChatId)===Number(saved.chatId)){
    go("messages");
    const thread=document.getElementById("chatThread"),list=document.getElementById("chatList");
    if(thread)thread.style.display="block";if(list)list.style.display="none";
    zyra5235BindProfileLinks();
    const input=document.getElementById("messageInput");if(input)input.focus({preventScroll:true});
  }else if(saved.screen==="profile")go("profile");
  else go("friends");
};

/* A navegação também aceita Enter/Espaço no avatar e no nome do amigo. */
document.addEventListener("DOMContentLoaded",zyra5235BindProfileLinks);
zyra5235BindProfileLinks();
</script>
</body></html>""")


# ============================================================
# ZYRA V5.23.6 — ajuste visual do menu Criar conforme referência
# ============================================================
HTML = re.sub(r'<title>ZYRA — V[0-9.]+</title>', '<title>ZYRA — V5.23.7</title>', HTML, count=1)
HTML = HTML.replace("</body></html>", r"""
<style>
#createChoiceModal .modal{width:min(100%,980px)!important;padding:clamp(24px,4vw,54px)!important;background:linear-gradient(150deg,#190d27,#100817)!important;border-color:#63317e!important}
#createChoiceModal .modal h2{font-size:clamp(28px,5vw,48px)!important;line-height:1.12!important;margin:0 0 18px!important}
#createChoiceModal .modal > p{font-size:clamp(16px,2.4vw,26px)!important;margin:0 0 28px!important;color:#c9b4d8!important}
#createChoiceModal .create-choice-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:clamp(12px,2.6vw,28px)!important;margin:0!important}
#createChoiceModal .create-choice{min-width:0!important;min-height:clamp(210px,38vh,480px)!important;padding:clamp(16px,3vw,36px)!important;border:1.5px solid #70418a!important;border-radius:clamp(22px,4vw,42px)!important;background:linear-gradient(145deg,#281438,#170d22)!important;color:#fff!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:clamp(12px,2vw,22px)!important;text-align:center!important;box-shadow:none!important}
#createChoiceModal .create-choice .create-choice-icon{display:flex!important;align-items:center!important;justify-content:center!important;width:clamp(66px,10vw,126px)!important;height:clamp(66px,10vw,126px)!important;font-size:clamp(42px,6vw,76px)!important;line-height:1!important;filter:none!important}
#createChoiceModal .create-choice:first-child .create-choice-icon{width:auto!important;height:auto!important;font-size:clamp(54px,7vw,92px)!important}
#createChoiceModal .create-choice:last-child .create-choice-icon{border-radius:18px!important;background:#ff9800!important;color:#fff!important;font-size:clamp(40px,5.5vw,70px)!important;box-shadow:0 5px 15px #ff980033!important}
#createChoiceModal .create-choice b{font-size:clamp(18px,3vw,32px)!important;line-height:1.2!important;text-align:center!important}
#createChoiceModal .create-choice small{max-width:100%!important;color:#c9b4d8!important;font-size:clamp(14px,2.5vw,26px)!important;line-height:1.35!important;font-weight:450!important}
#createChoiceModal .create-choice:active{transform:scale(.985)!important;border-color:#bd62ed!important}
#createChoiceModal .modalactions{margin-top:clamp(18px,3vw,34px)!important}
#createChoiceModal .modalactions button{min-height:clamp(54px,9vw,104px)!important;border:0!important;border-radius:clamp(16px,3vw,30px)!important;background:#392246!important;color:#f5eaff!important;font-size:clamp(18px,3vw,30px)!important}
body.zyra-light #createChoiceModal .modal{background:#fff!important;color:#24152f!important;border-color:#dfc9eb!important}
body.zyra-light #createChoiceModal .create-choice{background:linear-gradient(145deg,#fff,#f1e6f8)!important;color:#281a32!important;border-color:#d9bde9!important}
body.zyra-light #createChoiceModal .create-choice small{color:#715d80!important}
body.zyra-light #createChoiceModal .modalactions button{background:#f3eaf8!important;color:#281a32!important}
@media(max-width:390px){#createChoiceModal .modal{padding:22px 16px calc(22px + env(safe-area-inset-bottom))!important}#createChoiceModal .create-choice{min-height:190px!important;padding:12px 8px!important;border-radius:19px!important}#createChoiceModal .create-choice b{font-size:16px!important}#createChoiceModal .create-choice small{font-size:12px!important}}
</style>
<script>
(function(){const modal=document.getElementById("createChoiceModal");const grid=modal?.querySelector(".create-choice-grid");if(!grid)return;grid.innerHTML='<button type="button" class="create-choice" onclick="openPhotoComposer()"><span class="create-choice-icon" aria-hidden="true">📸</span><b>Foto / publicação</b><small>Partilha uma imagem e uma mensagem</small></button><button type="button" class="create-choice" onclick="openLoopFromCreate()"><span class="create-choice-icon" aria-hidden="true">▶</span><b>Loop / vídeo</b><small>Publica um vídeo curto</small></button>';})();
</script>

<script>
/* V5.23.7 — navegação robusta para SMS e notificações, sem alterar as APIs. */
(function(){
  const zyraGoCore5237 = window.go;
  if (typeof zyraGoCore5237 !== "function") return;

  window.go = function(id, el) {
    if (id === "messages" && el) {
      const isMessagesNav =
        el.matches?.('.tab[aria-label="Conversas"], .navbtn[aria-label="Conversas"]') ||
        el.closest?.('.tab[aria-label="Conversas"], .navbtn[aria-label="Conversas"]');
      if (isMessagesNav) {
        if (typeof window.closeChat === "function") {
          window.closeChat();
        } else {
          const thread = document.getElementById("chatThread");
          const list = document.getElementById("chatList");
          if (thread) thread.style.display = "none";
          if (list) list.style.display = "block";
        }
      }
    }

    const result = zyraGoCore5237.call(this, id, el);

    if (id === "messages") {
      const thread = document.getElementById("chatThread");
      const list = document.getElementById("chatList");
      if (!window.activeChatId) {
        if (thread) thread.style.display = "none";
        if (list) list.style.display = "block";
        if (typeof window.loadChats === "function") {
          Promise.resolve(window.loadChats()).catch(e =>
            console.warn("Não foi possível abrir a lista SMS:", e.message)
          );
        }
      }
    } else if (id === "alerts" && typeof window.loadNotifications === "function") {
      Promise.resolve(window.loadNotifications()).catch(e =>
        console.warn("Não foi possível abrir as notificações:", e.message)
      );
    }
    return result;
  };

  /* Os cartões e os controlos da página continuam a chamar os handlers existentes. */
  window.addEventListener("pageshow", function(){
    if (document.getElementById("alerts")?.classList.contains("active")) {
      Promise.resolve(window.loadNotifications?.()).catch(e =>
        console.warn("Notificações:", e.message)
      );
    }
  });
})();
</script>
</body></html>""")


# V5.23.8: restaurar o módulo SMS da versão V5.7 funcional, sem alterar o backend nem a base SQLite.
HTML = HTML.replace('</body></html>', '\n<!-- ZYRA V5.23.9: correção do clique na lista SMS da versão V5.7 funcional, com navegação compatível -->\n<script>\n(function(){\n  const $sms = id => document.getElementById(id);\n  window.loadChats = async function(){\n    const list=$sms(\'chatList\'); if(!list)return;\n    try{\n      const r=await socialRequest(\'/api/social/chats\');\n      const chats=r.chats||[]; window.zyraChatsCache=chats;\n      if(typeof renderChatNotes===\'function\')renderChatNotes(chats);\n      list.innerHTML=chats.length?chats.map(c=>`<button class="chatRow" onclick="openChat(${Number(c.id)},${jsString(c.name||\'Conversa\')})"><span class="avatar ${c.online?\'is-online\':\'\'}">${c.avatar?`<img class="chatAvatarPhoto" src="${c.avatar}" alt="">`:esc((c.name||\'Z\').slice(0,1).toUpperCase())}</span><span class="chatRow-main"><span class="chatRow-name"><b>${esc(c.name||\'Utilizador\')}</b><small class="chatRow-time">${esc(c.time_label||\'\')}</small></span><span class="chatRow-preview">${esc(c.last_message||\'Nova conversa\')}</span></span><span class="chatRow-end">${c.unread?`<span class="chat-unread">${Number(c.unread)}</span>`:\'\'}</span></button>`).join(\'\'):\'<div class="empty">Ainda não tens conversas. Abre o perfil de um amigo e toca em SMS para começar.</div>\';\n      if(typeof window.refreshMessageBadge===\'function\')await window.refreshMessageBadge();\n      return r;\n    }catch(e){list.innerHTML=`<div class="empty">${esc(e.message||\'Não foi possível carregar as conversas.\')}</div>`; if(typeof renderChatNotes===\'function\')renderChatNotes([]);}\n  };\n  window.openChat = async function(id,name){\n    const target=Number(id); if(!Number.isSafeInteger(target)||target<=0){toast(\'Não foi possível identificar esta conversa.\');return;}\n    try{\n      const pr=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(target)); const p=pr.profile||{};\n      if(!p.is_friend){toast(\'As mensagens privadas estão disponíveis apenas entre amigos.\');return;}\n      if(typeof zyra5235StopChatTimer===\'function\')zyra5235StopChatTimer(); else if(window.chatRefreshTimer)clearInterval(window.chatRefreshTimer);\n      if(typeof zyra5235SetActiveChat===\'function\')zyra5235SetActiveChat(target); else activeChatId=target;\n      go(\'messages\');\n      const list=$sms(\'chatList\'),thread=$sms(\'chatThread\'); if(list)list.style.display=\'none\';if(thread)thread.style.display=\'block\';\n      const title=$sms(\'chatTitle\');if(title)title.textContent=p.name||name||\'Conversa\';\n      const avatar=$sms(\'chatAvatar\');if(avatar)avatar.innerHTML=p.avatar?\'<img class="chatAvatarPhoto" alt="" src="\'+p.avatar+\'">\':esc((p.name||name||\'Z\').slice(0,1).toUpperCase());\n      const status=$sms(\'chatLoadStatus\');if(status)status.textContent=\'\';\n      if(typeof zyra5235BindProfileLinks===\'function\')zyra5235BindProfileLinks();\n      await window.refreshMessages(false);\n      if(typeof window.refreshChatPresence===\'function\')await window.refreshChatPresence();\n      if(window.chatRefreshTimer)clearInterval(window.chatRefreshTimer);\n      window.chatRefreshTimer=setInterval(()=>{if(Number(activeChatId)!==target||document.visibilityState!==\'visible\')return;Promise.resolve(window.refreshMessages(true)).catch(e=>console.warn(\'SMS:\',e.message));if(typeof window.refreshChatPresence===\'function\')window.refreshChatPresence()},4000);\n      if(typeof refreshMessageBadge===\'function\')await refreshMessageBadge();\n    }catch(e){toast(e.message||\'Não foi possível abrir esta conversa. Tenta novamente.\')}\n  };\n  window.refreshChatPresence=async function(){const target=Number(activeChatId||0);if(!target)return;try{const r=await socialRequest(\'/api/social/profile?id=\'+encodeURIComponent(target));const p=r.profile||{};const el=$sms(\'chatPresence\');if(el)el.innerHTML=p.online?\'<span class="presence-dot online"></span>Online\':\'<span class="presence-dot"></span>Offline\';const av=$sms(\'chatAvatar\');if(av)av.innerHTML=p.avatar?\'<img class="chatAvatarPhoto" src="\'+p.avatar+\'" alt="">\':esc((p.name||\'Z\').slice(0,1).toUpperCase())}catch(e){console.warn(\'Presença SMS:\',e.message)}};\n  window.refreshMessages=async function(silent=false){\n    const target=Number(activeChatId||0);if(!target)return null;\n    try{const r=await socialRequest(\'/api/social/messages?user_id=\'+encodeURIComponent(target));if(Number(activeChatId)!==target)return null;\n      const title=$sms(\'chatTitle\');if(title&&r.user?.name)title.textContent=r.user.name;const list=$sms(\'messageList\');\n      if(list){const msgs=r.messages||[];list.innerHTML=msgs.length?msgs.map(m=>`<div class="bubble ${m.mine?\'mine\':\'\'}">${m.image?`<img class="message-photo" src="${m.image}" alt="Fotografia enviada">`:\'\'}${m.body?`<div>${esc(m.body)}</div>`:\'\'}<small>${esc(m.time||\'\')}</small>${m.mine?`<span class="message-status">${m.read_at?\'Visualizada\':\'Enviada\'}</span>`:\'\'}</div>`).join(\'\'):\'<div class="empty">Esta conversa começou agora. Envia a primeira mensagem!</div>\';list.scrollTop=list.scrollHeight;}\n      const status=$sms(\'chatLoadStatus\');if(status)status.textContent=\'\';if(!silent)await window.loadChats();if(typeof window.refreshMessageBadge===\'function\')await window.refreshMessageBadge();return r;\n    }catch(e){console.warn(\'Atualização SMS:\',e.message);const status=$sms(\'chatLoadStatus\');if(status)status.textContent=\'Sem ligação momentânea. Vamos tentar novamente.\';if(!silent)toast(e.message||\'Não foi possível carregar as mensagens.\');return null;}\n  };\n  window.sendDirectMessage=async function(){const target=Number(activeChatId||0),input=$sms(\'messageInput\'),fileInput=$sms(\'messageImage\'),button=document.querySelector(\'#chatThread .sendMessage button.primary\');if(!target||!input){toast(\'Abre primeiro uma conversa.\');return;}const body=input.value.trim(),file=fileInput?.files?.[0]||null;if(!body&&!file){input.focus();return;}input.disabled=true;if(button)button.disabled=true;try{const image=file?await fileData(file):\'\';await socialRequest(\'/api/social/messages\',\'POST\',{user_id:target,text:body,image});if(Number(activeChatId)===target){input.value=\'\';if(fileInput)fileInput.value=\'\';const preview=$sms(\'messageImagePreview\');if(preview)preview.textContent=\'\';await window.refreshMessages(false);await window.loadChats();if(typeof window.refreshMessageBadge===\'function\')await window.refreshMessageBadge();}}catch(e){toast(e.message||\'Não foi possível enviar a mensagem. O texto continua disponível para tentar novamente.\')}finally{input.disabled=false;if(button)button.disabled=false;if(Number(activeChatId)===target)input.focus({preventScroll:true})}};\n  window.closeChat=function(){if(typeof zyra5235StopChatTimer===\'function\')zyra5235StopChatTimer();else if(window.chatRefreshTimer)clearInterval(window.chatRefreshTimer);if(typeof zyra5235SetActiveChat===\'function\')zyra5235SetActiveChat(null);else activeChatId=null;const thread=$sms(\'chatThread\'),list=$sms(\'chatList\');if(thread)thread.style.display=\'none\';if(list)list.style.display=\'block\';const status=$sms(\'chatLoadStatus\');if(status)status.textContent=\'\';Promise.resolve(window.loadChats()).catch(e=>console.warn(\'Lista SMS:\',e.message));if(typeof window.refreshMessageBadge===\'function\')window.refreshMessageBadge();};\n  window.insertMessageEmoji=window.insertMessageEmoji||function(){const input=$sms(\'messageInput\');if(input){input.value+=(input.value?\' \':\'\')+\'😊\';input.focus()}};\n  window.previewMessageImage=window.previewMessageImage||function(){const file=$sms(\'messageImage\')?.files?.[0],preview=$sms(\'messageImagePreview\');if(preview)preview.textContent=file?\'Fotografia selecionada: \'+file.name:\'\'};\n})();\n</script>\n' + '</body></html>')
HTML = HTML.replace('ZYRA — V5.23.7','ZYRA — V5.23.8')

HTML = HTML.replace("<title>ZYRA — V5.23.8</title>", "<title>ZYRA — V5.23.10</title>")

HTML = HTML.replace("</head>", '\n<style id="zyra-profile-polish-v52312">\n/* V5.23.12 — melhoria visual do perfil inspirada na referência enviada.\n   CSS incremental: não altera APIs, handlers, autenticação nem SQLite. */\n#profile.screen, #publicProfile.screen{padding-left:12px;padding-right:12px}\n#profile .profilecover, #publicProfile .profilecover{\n  height:clamp(150px,42vw,205px);border:0;border-radius:20px 20px 14px 14px;\n  margin:0 0 -43px;position:relative;isolation:isolate;overflow:hidden;\n  background-color:#261331;background-image:linear-gradient(125deg,#191021 0%,#512071 48%,#b02cbd 100%);\n  background-size:cover;background-position:center;box-shadow:inset 0 -32px 48px #10081755;\n}\n#profile .profilecover::after, #publicProfile .profilecover::after{\n  content:"";position:absolute;inset:0;pointer-events:none;\n  background:linear-gradient(180deg,#12091a08 35%,#12091a99 100%);\n}\n#profile .profilehead, #publicProfile .profilehead{\n  position:relative;z-index:1;align-items:flex-end;gap:13px;\n  padding:0 13px 17px;min-width:0;margin-bottom:4px;\n}\n#profile .profilehead .avatar, #publicProfile .profilehead .avatar{\n  width:94px;height:94px;flex:0 0 94px;border:4px solid var(--panel,#1b1025);\n  border-radius:50%;box-shadow:0 5px 20px #0007;font-size:27px;\n}\n#profile .profilehead h2, #publicProfile .profilehead h2{\n  font-size:clamp(21px,5.8vw,28px);font-weight:850;letter-spacing:-.45px;\n  line-height:1.15;margin:0 0 7px;overflow-wrap:anywhere;\n}\n#profile .profilehead .small, #publicProfile .profilehead .small{\n  display:block;font-size:13px;line-height:1.6;color:var(--muted,#cbb8d9);\n}\n#profile .friend-count-link, #publicProfile .friend-count-link{\n  padding:0;border:0;background:transparent;color:inherit;font:inherit;\n  text-align:left;min-height:0;display:inline;\n}\n#profile .friend-count-link b, #publicProfile .friend-count-link b{color:var(--text,#fff);font-weight:850}\n#profile > .card, #publicProfile > .card{\n  padding:16px;border-radius:19px;border:1px solid var(--border,#49305a);\n  background:linear-gradient(145deg,var(--card,#21152b),var(--panel,#181020));\n  box-shadow:0 7px 22px #0002;margin:8px 0 14px;\n}\n#bioText, #publicBio{font-size:15px;line-height:1.65;overflow-wrap:anywhere;margin-bottom:9px}\n#profileCitySummary, #publicProfile .card > .small{display:block;font-size:13px;line-height:1.55}\n#profile .profile-info-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin:15px 0}\n#profile .profile-info-chip{padding:12px;border-radius:14px;background:#ffffff06;border-color:var(--border,#49305a)}\n#profile .profile-info-chip b{font-size:10px;letter-spacing:.65px;text-transform:uppercase;color:var(--muted,#cbb8d9)}\n#profile .profile-info-chip span{font-size:13px;line-height:1.45;font-weight:650}\n#profile .actions, #publicActions{display:flex;gap:9px;flex-wrap:wrap;margin-top:14px}\n#profile .actions button, #publicActions button{flex:1;min-width:125px;min-height:46px;border-radius:14px;font-weight:750}\n#profile .actions .primary, #publicActions .primary{box-shadow:0 5px 16px #8b20ff30}\n#profile .profiletabs{display:flex;gap:5px;justify-content:flex-start;overflow-x:auto;overscroll-behavior-x:contain;padding:5px 0 9px;margin:12px 0 14px;border-bottom:1px solid var(--border,#49305a);scrollbar-width:none}\n#profile .profiletabs::-webkit-scrollbar{display:none}\n#profile .profiletabs button{flex:0 0 auto;min-height:40px;padding:9px 16px;border-radius:12px;border:0;background:transparent;color:var(--muted,#cbb8d9);font-weight:750}\n#profile .profiletabs button:focus-visible{outline:2px solid #c45cff;outline-offset:1px}\n#profile .loop-create-row{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:12px;border:1px solid var(--border,#49305a);border-radius:15px;margin:10px 0 14px;background:#ffffff05}\n#profile .loop-create-row span{font-size:13px;color:var(--muted,#cbb8d9)}\n#profile .loop-create-row button{min-height:40px;border-radius:12px}\n#profilePosts, #publicPosts{min-width:0}\n#publicProfile .public-profile-hero{padding-bottom:8px}\n#publicProfile .public-profile-hero .profilecover{margin-bottom:-43px}\n#publicProfile .public-profile-stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;padding:13px 0 2px}\n#publicProfile .public-profile-stats > span{padding:11px 12px;border:1px solid var(--border,#49305a);border-radius:13px;background:#ffffff05;min-width:0}\n#publicProfile .public-profile-actions{gap:8px;margin-top:14px}\n#publicProfile .public-profile-actions button{flex:1;min-width:125px;min-height:44px;border-radius:13px;font-weight:750}\n#publicProfile > .title{margin:18px 2px 10px}\nbody.zyra-light #profile > .card, body.zyra-light #publicProfile > .card{\n  background:linear-gradient(145deg,#fff,#f8f2fc);border-color:#e4d5ee;box-shadow:0 6px 18px #55336b0d\n}\nbody.zyra-light #profile .profile-info-chip, body.zyra-light #publicProfile .public-profile-stats > span,\nbody.zyra-light #profile .loop-create-row{background:#f8f1fc;border-color:#e4d5ee}\nbody.zyra-light #profile .profilecover, body.zyra-light #publicProfile .profilecover{box-shadow:inset 0 -32px 48px #26133133}\n@media(max-width:380px){\n  #profile .profilehead, #publicProfile .profilehead{gap:10px;padding-left:8px;padding-right:8px}\n  #profile .profilehead .avatar, #publicProfile .profilehead .avatar{width:82px;height:82px;flex-basis:82px}\n  #profile .profile-info-grid{grid-template-columns:1fr}\n  #publicProfile .public-profile-stats{grid-template-columns:1fr 1fr}\n  #profile > .card, #publicProfile > .card{padding:13px}\n}\n</style>\n' + "</head>", 1)

# Fixa o número de versão visível depois de todas as extensões HTML.
HTML = re.sub(r"<title>ZYRA — [^<]+</title>", "<title>ZYRA — V5.23.16</title>", HTML, count=1)

# V5.23.13 — corrigir ações repetidas no perfil e reduzir a altura da capa.
# Alteração incremental no HTML servido; não modifica APIs nem a base SQLite.
HTML = HTML.replace("<title>ZYRA — V5.23.12</title>", "<title>ZYRA — V5.23.13</title>", 1)
HTML = HTML.replace("ZYRA V5.23.12 iniciada", "ZYRA V5.23.14 iniciada", 1)
HTML = HTML.replace("</body></html>", r"""
<style id="zyra-profile-fix-v52313">
/* Capa baixa; o nome fica visualmente abaixo da capa. */
#profile .profilecover, #publicProfile .profilecover,
#publicProfile .public-profile-hero .profilecover {
  height:82px !important; min-height:82px !important; max-height:82px !important;
  margin:0 !important; border-radius:15px 15px 10px 10px !important;
  box-shadow:none !important;
}
#profile .profilehead, #publicProfile .profilehead,
#publicProfile .public-profile-hero .profilehead {
  margin-top:0 !important; padding-top:0 !important;
  align-items:flex-end !important; position:relative; z-index:2;
}
#profile .profilehead .avatar, #publicProfile .profilehead .avatar {
  margin-top:-22px !important; position:relative; z-index:3;
}
#profile .profilehead h2, #publicProfile .profilehead h2 {
  position:relative; z-index:4; text-shadow:none !important;
}
#publicProfile .public-profile-hero {padding-bottom:8px !important}
#publicProfile .public-profile-hero .profilehead {padding-bottom:12px !important}
#publicActions {display:flex;flex-wrap:wrap;gap:8px}
#publicActions button {flex:1 1 125px;min-width:0;min-height:44px;border-radius:13px;font-weight:750}
#publicActions .zyra-profile-action-secondary {background:#352044;border:1px solid #58316f;color:inherit}
@media(max-width:390px){
  #profile .profilecover, #publicProfile .profilecover,
  #publicProfile .public-profile-hero .profilecover {height:68px !important;min-height:68px !important;max-height:68px !important}
  #profile .profilehead, #publicProfile .profilehead {gap:10px !important}
  #profile .profilehead .avatar, #publicProfile .profilehead .avatar {margin-top:-18px !important}
}
</style>
<script>
/* Limpa os botões duplicados adicionados por versões anteriores e cria ações distintas. */
(function(){
  const priorViewProfile = window.viewUserProfile;
  window.viewUserProfile = async function(id){
    const target = Number(id);
    const own = Number(window.currentUser?.id || 0);
    const actions = document.getElementById("publicActions");
    let wasFriend = false;
    if (typeof priorViewProfile === "function") {
      await priorViewProfile.call(window, id);
    }
    if (!actions || !target || target === own) return;
    /* Só o botão original do perfil indica que já eram amigos; os botões duplicados
       das extensões anteriores são identificados pelas classes zyra-*. */
    wasFriend = !!actions.querySelector('button[onclick*="openChat"]:not(.zyra-profile-sms):not(.zyra-start-sms)');
    const name = document.getElementById("publicName")?.textContent || "Conversa";
    actions.replaceChildren();
    if (wasFriend) {
      const sms = document.createElement("button");
      sms.type = "button"; sms.className = "primary"; sms.textContent = "✉ Enviar SMS";
      sms.addEventListener("click", () => window.openChat(target, name));
      actions.appendChild(sms);
    } else {
      const add = document.createElement("button");
      add.type = "button"; add.className = "primary"; add.textContent = "＋ Adicionar amigo";
      add.addEventListener("click", () => {
        if (typeof window.sendFriendRequest === "function") window.sendFriendRequest(target);
        else if (typeof sendFriendRequest === "function") sendFriendRequest(target);
        else if (typeof toast === "function") toast("A opção de amizade não está disponível.");
      });
      actions.appendChild(add);
    }
    const friends = document.createElement("button");
    friends.type = "button"; friends.className = "zyra-profile-action-secondary";
    friends.textContent = "👥 Ver amigos";
    friends.addEventListener("click", () => {
      if (typeof window.openProfileFriends === "function") window.openProfileFriends(target);
      else if (typeof openProfileFriends === "function") openProfileFriends(target);
    });
    actions.appendChild(friends);
    const posts = document.createElement("button");
    posts.type = "button"; posts.className = "zyra-profile-action-secondary";
    posts.textContent = "▤ Publicações";
    posts.addEventListener("click", () => document.getElementById("publicPosts")?.scrollIntoView({behavior:"smooth",block:"start"}));
    actions.appendChild(posts);
  };
})();
</script>
</body></html>""")



# V5.23.14 — melhorar as informações visíveis nos perfis, sem alterar APIs ou SQLite.
HTML = HTML.replace("</body></html>", r"""
<style id="zyra-profile-info-v52314">
#publicProfile .zyra-profile-details{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:13px 0 2px}
#publicProfile .zyra-profile-detail{min-width:0;padding:11px 9px;border:1px solid #58336b;border-radius:13px;background:#ffffff06}
#publicProfile .zyra-profile-detail strong{display:block;font-size:10px;letter-spacing:.45px;color:#c9a9dc;margin-bottom:5px;text-transform:uppercase}
#publicProfile .zyra-profile-detail span{display:block;font-size:13px;font-weight:700;overflow-wrap:anywhere;line-height:1.35}
#publicProfile .public-profile-stats{margin-top:12px}
@media(max-width:390px){#publicProfile .zyra-profile-details{gap:6px}#publicProfile .zyra-profile-detail{padding:9px 7px}#publicProfile .zyra-profile-detail span{font-size:12px}}
body.zyra-light #publicProfile .zyra-profile-detail{background:#f8f1fc;border-color:#e4d5ee}
</style>
<script>
(function(){
  function updateZYRAProfileDetails(){
    const root=document.getElementById('publicProfile');
    if(!root)return;
    const stats=root.querySelector('.public-profile-stats');
    if(!stats)return;
    let panel=root.querySelector('#zyraPublicProfileDetails');
    if(!panel){
      panel=document.createElement('div');
      panel.id='zyraPublicProfileDetails';
      panel.className='zyra-profile-details';
      panel.innerHTML='<div class="zyra-profile-detail"><strong>Identificação</strong><span id="zyraPublicProfileId">Membro ZYRA</span></div><div class="zyra-profile-detail"><strong>Publicações</strong><span id="zyraPublicProfilePostCount">0</span></div><div class="zyra-profile-detail"><strong>Presença</strong><span id="zyraPublicProfilePresence">Indisponível</span></div>';
      stats.insertAdjacentElement('afterend',panel);
    }
    const id=Number(window.zyraViewedProfileId||0);
    const idEl=document.getElementById('zyraPublicProfileId');
    if(idEl)idEl.textContent=id>0?'Membro ZYRA #'+id:'Membro ZYRA';
    const postBox=document.getElementById('publicPosts');
    const countEl=document.getElementById('zyraPublicProfilePostCount');
    if(countEl&&postBox){
      const cards=postBox.querySelectorAll('article.post, .post');
      countEl.textContent=String(cards.length);
    }
    const presence=document.getElementById('publicPresence');
    const presenceEl=document.getElementById('zyraPublicProfilePresence');
    if(presenceEl){
      const txt=(presence?.innerText||'').trim();
      presenceEl.textContent=/online/i.test(txt)?'Online':(/offline/i.test(txt)?'Offline':'Estado indisponível');
    }
  }
  const prior=window.viewUserProfile;
  if(typeof prior==='function'){
    window.viewUserProfile=async function(id){
      const result=await prior.apply(this,arguments);
      updateZYRAProfileDetails();
      setTimeout(updateZYRAProfileDetails,250);
      setTimeout(updateZYRAProfileDetails,900);
      return result;
    };
  }
  document.addEventListener('DOMContentLoaded',updateZYRAProfileDetails);
})();
</script>
</body></html>""")

# Normaliza o título final após todas as camadas HTML/CSS/JS incrementais.
HTML = re.sub(r"<title>.*?</title>", "<title>ZYRA — V5.23.17</title>", HTML, count=1, flags=re.IGNORECASE)


# ZYRA V5.23.18 — perfil inspirado diretamente na referência visual enviada.
# Mantém os dados e handlers existentes; não altera APIs nem o esquema SQLite.
HTML = HTML.replace("</body></html>", r"""
<style id="zyra-profile-reference-v52318">
/* Cabeçalho de perfil: capa, avatar sobreposto e nome em destaque */
#profile.screen,#publicProfile.screen{padding:14px 12px 24px}
#profile .profilecover,#publicProfile .profilecover{
  height:clamp(185px,58vw,270px)!important;min-height:0!important;max-height:270px!important;
  margin:0!important;border-radius:0!important;border:0!important;overflow:hidden;
  background-color:#281038;background-image:linear-gradient(125deg,#230d37,#7c16b9 55%,#e02ac8);
  background-size:cover;background-position:center;position:relative;box-shadow:none!important
}
#profile .profilecover:after,#publicProfile .profilecover:after{
  content:"";position:absolute;inset:0;background:linear-gradient(180deg,#08030a00 55%,#08030a66);pointer-events:none
}
#profile .profilehead,#publicProfile .profilehead{
  display:flex!important;align-items:flex-end!important;gap:13px!important;
  padding:0 12px 12px!important;margin-top:-62px!important;position:relative!important;z-index:2!important;
  min-width:0
}
#profile .profilehead .avatar,#publicProfile .profilehead .avatar{
  width:112px!important;height:112px!important;flex:0 0 112px!important;
  border:4px solid #160b20!important;border-radius:50%!important;
  box-shadow:0 0 0 3px #9e20f4,0 0 18px #d72cff66!important;background:#24102e
}
#profile .profilehead .avatar img,#publicProfile .profilehead .avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}
#profile .profilehead h2,#publicProfile .profilehead h2{
  font-size:clamp(24px,6vw,32px)!important;font-weight:850!important;line-height:1.1!important;
  margin:0 0 7px!important;overflow-wrap:anywhere;text-shadow:0 2px 8px #0008
}
#profile .profilehead .small,#publicProfile .profilehead .small{font-size:13px!important;line-height:1.5;color:#d4c3df!important}
#profile .card,#publicProfile > .card{
  margin:7px 0 13px!important;padding:17px!important;border-radius:20px!important;
  background:linear-gradient(145deg,#1d102b,#160b21)!important;border:1px solid #51236c!important;
  box-shadow:0 7px 22px #0005!important
}
#profile #bioText,#publicProfile #publicBio{font-size:16px;line-height:1.55;margin-bottom:10px;overflow-wrap:anywhere}
#profile .profile-info-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
#profile .profile-info-chip{border-radius:14px;padding:12px;background:#ffffff08;border-color:#54306b}
#profile .profile-info-chip b{font-size:10px;letter-spacing:.55px}
#profile .profile-info-chip span{font-size:13px;font-weight:700}
#profile .actions,#publicProfile .public-profile-actions{display:flex;gap:9px;flex-wrap:wrap;margin-top:14px}
#profile .actions button,#publicProfile .public-profile-actions button{
  flex:1;min-width:125px;min-height:49px;border-radius:14px;font-weight:800
}
#profile .profiletabs{
  display:flex!important;justify-content:space-around!important;gap:2px!important;overflow-x:auto;
  border:1px solid #572475!important;border-radius:16px!important;padding:5px!important;
  margin:15px 0!important;background:#13091e;scrollbar-width:none
}
#profile .profiletabs button{
  flex:1 0 auto!important;min-height:47px!important;padding:10px 13px!important;
  border:0!important;border-radius:13px!important;color:#e8d8f2!important;font-weight:700!important;
  white-space:nowrap
}
#profile .profiletabs button.active{background:linear-gradient(110deg,#7715ec,#d51fca)!important;color:#fff!important}
#profile .loop-create-row{border:1px solid #4d2862;border-radius:15px;padding:11px 13px;background:#1b1026;margin:10px 0 14px}
#publicProfile .public-profile-hero{padding:0!important}
#publicProfile .public-profile-hero .profilecover{height:clamp(185px,58vw,270px)!important;margin:0!important}
#publicProfile .public-profile-stats{
  display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px!important;padding:13px 0 0!important
}
#publicProfile .public-profile-stats>span{
  display:block;padding:12px;border:1px solid #523067;border-radius:13px;background:#ffffff08;min-width:0
}
#publicProfile .public-profile-stats .friend-count-link{color:#fff}
#publicProfile .public-profile-actions button{font-size:14px}
.zyra-profile-reference-section{margin:12px 0;padding:16px;border:1px solid #582477;border-radius:19px;background:linear-gradient(145deg,#1b0d29,#12091c)}
.zyra-profile-reference-section h3{font-size:18px;margin:0 0 12px}
.zyra-profile-reference-row{display:flex;align-items:center;gap:13px;padding:9px 2px;color:#f4eafa;font-size:14px}
.zyra-profile-reference-row .ref-icon{width:32px;flex:0 0 32px;text-align:center;color:#d34cff;font-size:24px}
.zyra-profile-contact{width:100%;display:flex;align-items:center;justify-content:space-between;gap:10px;
  background:transparent;border:0;color:inherit;text-align:left;font-weight:800;font-size:16px;padding:2px 0}
.zyra-profile-contact-content{display:none;padding-top:10px;color:#d7c7e2;font-size:13px;line-height:1.5}
.zyra-profile-contact-content.open{display:block}
#publicProfile .title{margin:18px 3px 10px}
body.zyra-light #profile .card,body.zyra-light #publicProfile>.card,
body.zyra-light .zyra-profile-reference-section{background:linear-gradient(145deg,#fff,#f7effc)!important;color:#25152f;border-color:#dfc8eb!important}
body.zyra-light .zyra-profile-reference-row,body.zyra-light .zyra-profile-contact-content{color:#493657}
body.zyra-light #profile .profiletabs{background:#fff;border-color:#e0cce9!important}
body.zyra-light #profile .profiletabs button{color:#60466e!important}
body.zyra-light #profile .profile-info-chip,body.zyra-light #publicProfile .public-profile-stats>span{background:#f8f1fc;border-color:#e4d5ee}
@media(max-width:390px){
 #profile .profilehead,#publicProfile .profilehead{gap:10px!important;padding-left:8px!important;padding-right:8px!important}
 #profile .profilehead .avatar,#publicProfile .profilehead .avatar{width:94px!important;height:94px!important;flex-basis:94px!important}
 #profile .profile-info-grid{grid-template-columns:1fr}
 #profile .card,#publicProfile>.card{padding:14px!important}
 #profile .profiletabs button{padding:9px 11px!important;font-size:13px}
}
</style>
<script id="zyra-profile-reference-v52318">
(function(){
  const $=id=>document.getElementById(id);
  function makeSection(root,id,title,rows){
    let box=$(id);
    if(!box){box=document.createElement('section');box.id=id;box.className='zyra-profile-reference-section';}
    box.innerHTML='<h3>'+title+'</h3>'+rows.map(r=>'<div class="zyra-profile-reference-row"><span class="ref-icon">'+r[0]+'</span><span>'+r[1]+'</span></div>').join('');
    return box;
  }
  function decorateOwnProfile(){
    const root=$('profile');if(!root)return;
    const tabs=root.querySelector('.profiletabs');
    if(tabs){
      const labels=[['all','Tudo'],['photo','Fotos'],['loop','Reels'],['mention','Menções']];
      labels.forEach(([key,label])=>{
        let b=tabs.querySelector('[data-profile-filter="'+key+'"]');
        if(!b){
          b=document.createElement('button');b.type='button';b.dataset.profileFilter=key;
          b.onclick=()=>window.profileFilter?.(key,b);tabs.appendChild(b);
        }
        b.textContent=label;
      });
    }
    const mainCard=root.querySelector(':scope > .card');
    if(mainCard&&!$('zyraOwnPersonalDetails')){
      const section=document.createElement('section');section.id='zyraOwnPersonalDetails';
      section.className='zyra-profile-reference-section';
      section.innerHTML='<h3>Dados pessoais</h3><div class="zyra-profile-reference-row"><span class="ref-icon">📍</span><span id="zyraOwnCity">Localização não indicada</span></div>';
      mainCard.insertAdjacentElement('afterend',section);
      const details=document.createElement('section');details.id='zyraOwnDetails';details.className='zyra-profile-reference-section';
      details.innerHTML='<h3>Detalhes</h3><div class="zyra-profile-reference-row"><span class="ref-icon">☆</span><span>Perfil ZYRA</span></div><div class="zyra-profile-reference-row"><span class="ref-icon">◷</span><span id="zyraOwnPresence">Estado de presença</span></div><div class="zyra-profile-reference-row"><span class="ref-icon">⌖</span><span id="zyraOwnLocation">Angola</span></div>';
      section.insertAdjacentElement('afterend',details);
      const contact=document.createElement('section');contact.id='zyraOwnContact';contact.className='zyra-profile-reference-section';
      contact.innerHTML='<button type="button" class="zyra-profile-contact" aria-expanded="false"><span>Informações de contacto</span><span>›</span></button><div class="zyra-profile-contact-content">As informações privadas da tua conta continuam protegidas. Podes gerir os teus dados nas definições do perfil.</div>';
      contact.querySelector('button').addEventListener('click',function(){const c=contact.querySelector('.zyra-profile-contact-content');const open=c.classList.toggle('open');this.setAttribute('aria-expanded',String(open));this.lastElementChild.textContent=open?'⌄':'›';});
      details.insertAdjacentElement('afterend',contact);
    }
    const city=$('profileCity');if($('zyraOwnCity'))$('zyraOwnCity').textContent=city?.textContent?.replace(/^📍\s*/,'')||'Localização não indicada';
    if($('zyraOwnLocation'))$('zyraOwnLocation').textContent=city?.textContent?.replace(/^📍\s*/,'')||'Localização não indicada';
    if($('zyraOwnPresence'))$('zyraOwnPresence').textContent=$('profilePresence')?.textContent||'Presença da conta';
  }
  function decoratePublicProfile(){
    const root=$('publicProfile');if(!root)return;
    const hero=root.querySelector('.public-profile-hero');
    if(hero){
      let stats=hero.querySelector('.public-profile-stats');
      if(stats){
        const member=$('publicMemberLabel');
        if(member)member.textContent='Membro da comunidade ZYRA';
      }
    }
    const card=root.querySelector(':scope > .card');
    if(card&&!$('zyraPublicPersonalDetails')){
      const section=document.createElement('section');section.id='zyraPublicPersonalDetails';
      section.className='zyra-profile-reference-section';
      section.innerHTML='<h3>Dados pessoais</h3><div class="zyra-profile-reference-row"><span class="ref-icon">📍</span><span id="zyraPublicCityValue">Localização não indicada</span></div>';
      card.insertAdjacentElement('afterend',section);
      const details=document.createElement('section');details.id='zyraPublicDetails';details.className='zyra-profile-reference-section';
      details.innerHTML='<h3>Detalhes</h3><div class="zyra-profile-reference-row"><span class="ref-icon">☆</span><span>Perfil ZYRA</span></div><div class="zyra-profile-reference-row"><span class="ref-icon">◷</span><span id="zyraPublicPresenceValue">Presença indisponível</span></div><div class="zyra-profile-reference-row"><span class="ref-icon">⌖</span><span id="zyraPublicLocationValue">Localização não indicada</span></div>';
      section.insertAdjacentElement('afterend',details);
      const contact=document.createElement('section');contact.id='zyraPublicContact';contact.className='zyra-profile-reference-section';
      contact.innerHTML='<button type="button" class="zyra-profile-contact" aria-expanded="false"><span>Informações de contacto</span><span>›</span></button><div class="zyra-profile-contact-content">As informações de contacto não são apresentadas publicamente por segurança.</div>';
      contact.querySelector('button').addEventListener('click',function(){const c=contact.querySelector('.zyra-profile-contact-content');const open=c.classList.toggle('open');this.setAttribute('aria-expanded',String(open));this.lastElementChild.textContent=open?'⌄':'›';});
      details.insertAdjacentElement('afterend',contact);
    }
    const city=$('publicCity')?.textContent||'Localização não indicada';
    if($('zyraPublicCityValue'))$('zyraPublicCityValue').textContent=city;
    if($('zyraPublicLocationValue'))$('zyraPublicLocationValue').textContent=city;
    if($('zyraPublicPresenceValue'))$('zyraPublicPresenceValue').textContent=$('publicPresence')?.textContent||'Presença indisponível';
  }
  const priorUpdate=window.updateProfile;
  if(typeof priorUpdate==='function')window.updateProfile=function(){const v=priorUpdate.apply(this,arguments);decorateOwnProfile();return v;};
  const priorRender=window.renderProfile;
  if(typeof priorRender==='function')window.renderProfile=async function(){const v=await priorRender.apply(this,arguments);decorateOwnProfile();return v;};
  const priorView=window.viewUserProfile;
  if(typeof priorView==='function')window.viewUserProfile=async function(){const v=await priorView.apply(this,arguments);decoratePublicProfile();return v;};
  document.addEventListener('DOMContentLoaded',function(){decorateOwnProfile();decoratePublicProfile();});
  decorateOwnProfile();decoratePublicProfile();
})();
</script>
</body></html>""", 1)

HTML = re.sub(r"<title>.*?</title>", "<title>ZYRA — V5.23.18</title>", HTML, count=1, flags=re.IGNORECASE)


# ZYRA V5.23.19 — reprodução fiel do perfil da imagem de referência.
# Mantém os endpoints e os dados atuais; pedidos de amizade usam a API existente.
HTML = HTML.replace("</body></html>", r"""
<style id="zyra-profile-reference-v52319">
/* Perfil público: capa ampla, avatar sobreposto, identidade neon roxo/rosa. */
#publicProfile.screen{padding:0 0 30px!important}
#publicProfile>.miniAction{margin:12px 14px 10px!important;position:relative;z-index:3}
#publicProfile .public-profile-hero{padding:0!important;margin:0!important;position:relative}
#publicProfile .public-profile-hero .profilecover{
 height:clamp(220px,66vw,310px)!important;min-height:220px!important;max-height:310px!important;
 margin:0!important;border-radius:0!important;border:0!important;position:relative!important;
 background-color:#2a0b43!important;background-image:linear-gradient(120deg,#210a38 0%,#7715b7 48%,#d321c5 100%);
 background-size:cover!important;background-position:center!important;box-shadow:none!important;overflow:hidden
}
#publicProfile .public-profile-hero .profilecover:after{
 content:"";position:absolute;inset:0;background:linear-gradient(180deg,#07020b00 55%,#08020f66 100%);pointer-events:none
}
#publicProfile .public-profile-hero .profilehead{
 position:relative!important;z-index:2!important;display:flex!important;align-items:flex-end!important;
 gap:15px!important;padding:0 22px 14px!important;margin-top:-104px!important;min-height:126px
}
#publicProfile .public-profile-hero .profilehead .avatar{
 width:116px!important;height:116px!important;flex:0 0 116px!important;border-radius:50%!important;
 border:4px solid #170a23!important;box-shadow:0 0 0 3px #a51cff,0 0 19px #dc2cff88!important;
 background:#24102f!important;overflow:hidden!important
}
#publicProfile .public-profile-hero .profilehead .avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}
#publicProfile .public-profile-hero .profilehead>div{min-width:0;flex:1;padding:0 0 8px!important}
#publicProfile #publicName{font-size:clamp(25px,7vw,34px)!important;font-weight:850!important;line-height:1.1!important;margin:0 0 8px!important;overflow-wrap:anywhere;text-shadow:0 2px 8px #0008}
#publicProfile .public-profile-hero .profilehead .small{font-size:14px!important;line-height:1.5!important;color:#f0dff8!important}
#publicProfile>.card{
 margin:8px 14px 14px!important;padding:18px!important;border-radius:21px!important;
 background:linear-gradient(145deg,#1d102b,#13091d)!important;border:1px solid #56236e!important;
 box-shadow:0 7px 24px #0005!important
}
#publicProfile .public-profile-bio{font-size:16px!important;line-height:1.55!important;margin-bottom:10px;overflow-wrap:anywhere}
#publicProfile .public-profile-hero .profilehead .small:after{content:""}
#publicProfile .public-profile-stats{display:flex!important;gap:6px 10px!important;flex-wrap:wrap!important;padding:4px 0 0!important;color:#e5d4ef!important;font-size:14px!important}
#publicProfile .public-profile-stats>span{padding:0!important;border:0!important;background:transparent!important}
#publicProfile .public-profile-stats b{color:#d946ff!important;font-weight:850}
#publicProfile .public-profile-actions{display:grid!important;grid-template-columns:1fr 1fr!important;gap:10px!important;margin-top:17px!important}
#publicProfile .public-profile-actions button{min-width:0!important;min-height:52px!important;border-radius:14px!important;font-size:15px!important;font-weight:800!important;background:#291433!important;border:1px solid #71308f!important}
#publicProfile .public-profile-actions button:first-child{background:linear-gradient(100deg,#8415ff,#e122cf)!important;border:0!important;box-shadow:0 5px 18px #a11aff44}
#publicProfile .public-profile-tabs{display:flex!important;justify-content:space-around!important;gap:2px!important;overflow-x:auto!important;
 margin:15px 14px 16px!important;padding:5px!important;border:1px solid #572475!important;border-radius:16px!important;
 background:#13091e!important;scrollbar-width:none}
#publicProfile .public-profile-tabs::-webkit-scrollbar{display:none}
#publicProfile .public-profile-tabs button{flex:1 0 auto!important;min-height:47px!important;padding:10px 13px!important;border:0!important;border-radius:13px!important;background:transparent!important;color:#e9d8f3!important;font-weight:750!important;white-space:nowrap}
#publicProfile .public-profile-tabs button.active{background:linear-gradient(110deg,#7715ec,#d51fca)!important;color:white!important;box-shadow:0 0 13px #a020ef55}
#publicProfile .zyra-reference-info{margin:12px 14px!important;padding:17px 18px!important;border:1px solid #67278a!important;border-radius:20px!important;background:linear-gradient(145deg,#1d0c2b,#12091d)!important;box-shadow:0 7px 22px #0004}
#publicProfile .zyra-reference-info h3{font-size:19px!important;font-weight:850!important;margin:0 0 14px!important}
#publicProfile .zyra-reference-row{display:flex;align-items:center;gap:15px;padding:8px 0;color:#f1e7f7;font-size:15px;min-width:0}
#publicProfile .zyra-reference-row .ico{width:34px;flex:0 0 34px;text-align:center;color:#d34cff;font-size:26px}
#publicProfile .zyra-reference-contact{display:flex;align-items:center;justify-content:space-between;width:100%;padding:2px 0;background:none;border:0;color:inherit;text-align:left;font-size:17px;font-weight:850}
#publicProfile .zyra-reference-contact-content{display:none;padding-top:12px;color:#d8c4e5;font-size:13px;line-height:1.5}
#publicProfile .zyra-reference-contact-content.open{display:block}
#publicProfile>.title{margin:20px 16px 12px!important;font-size:21px!important}
#publicProfile #publicPosts{margin:0 14px}
/* Perfil próprio: a mesma linguagem visual, sem retirar editar/partilhar. */
#profile.screen{padding:0 12px 28px!important}
#profile .profilecover{height:clamp(220px,66vw,300px)!important;min-height:220px!important;max-height:300px!important;margin:0 -12px -95px!important;border-radius:0!important;position:relative!important;background-color:#2a0b43!important;background-image:linear-gradient(120deg,#210a38,#7715b7 48%,#d321c5)!important}
#profile .profilehead{position:relative!important;z-index:2!important;align-items:flex-end!important;gap:14px!important;padding:0 12px 14px!important;min-height:126px}
#profile .profilehead .avatar{width:112px!important;height:112px!important;flex:0 0 112px!important;border:4px solid #170a23!important;box-shadow:0 0 0 3px #a51cff,0 0 19px #dc2cff88!important}
#profile .profilehead h2{font-size:clamp(25px,7vw,34px)!important;font-weight:850!important}
#profile>.card{margin:12px 0 14px!important;padding:18px!important;border-radius:21px!important;background:linear-gradient(145deg,#1d102b,#13091d)!important;border:1px solid #56236e!important}
#profile .profiletabs{display:flex!important;justify-content:space-around!important;gap:2px!important;overflow-x:auto!important;padding:5px!important;margin:15px 0 16px!important;border:1px solid #572475!important;border-radius:16px!important;background:#13091e!important}
#profile .profiletabs button{flex:1 0 auto!important;min-height:47px!important;padding:10px 13px!important;border:0!important;border-radius:13px!important;background:transparent!important;color:#e9d8f3!important;font-weight:750!important;white-space:nowrap}
#profile .profiletabs button.active{background:linear-gradient(110deg,#7715ec,#d51fca)!important;color:white!important}
#profile .zyra-profile-reference-section{margin:12px 0!important;padding:17px 18px!important;border:1px solid #67278a!important;border-radius:20px!important;background:linear-gradient(145deg,#1d0c2b,#12091d)!important}
@media(max-width:390px){
 #publicProfile .public-profile-hero .profilehead{gap:11px!important;padding-left:17px!important;padding-right:14px!important}
 #publicProfile .public-profile-hero .profilehead .avatar{width:98px!important;height:98px!important;flex-basis:98px!important}
 #publicProfile>.card{padding:15px!important;margin-left:10px!important;margin-right:10px!important}
 #publicProfile .zyra-reference-info{margin-left:10px!important;margin-right:10px!important;padding:15px!important}
 #publicProfile .public-profile-actions button{font-size:13px!important}
}
body.zyra-light #publicProfile>.card,body.zyra-light #publicProfile .zyra-reference-info,body.zyra-light #profile>.card,body.zyra-light #profile .zyra-profile-reference-section{background:linear-gradient(145deg,#fff,#f7effc)!important;color:#281533!important;border-color:#dfc8eb!important}
body.zyra-light #publicProfile .zyra-reference-row{color:#493657}
</style>
<script id="zyra-profile-reference-functionality-v52319">
(function(){
 const $=id=>document.getElementById(id);
 function makePublicTabs(){
  const root=$('publicProfile');if(!root)return;
  let tabs=root.querySelector('.public-profile-tabs');
  if(!tabs){tabs=document.createElement('div');tabs.className='public-profile-tabs';const card=root.querySelector(':scope > .card');if(card)card.insertAdjacentElement('afterend',tabs);}
  const names=[['all','Tudo'],['photo','Fotos'],['loop','Reels'],['mention','Menções']];
  tabs.innerHTML=names.map(([k,n],i=>'<button type="button" data-public-filter="'+k+'" class="'+(i===0?'active':'')+'">'+n+'</button>').join('');
  tabs.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{
   tabs.querySelectorAll('button').forEach(x=>x.classList.toggle('active',x===b));
   const posts=$('publicPosts');if(!posts)return;
   const cards=[...posts.querySelectorAll('.profilePost')];
   cards.forEach(card=>{const hasPhoto=!!card.querySelector('img');card.style.display=(b.dataset.publicFilter==='all'||(b.dataset.publicFilter==='photo'&&hasPhoto))?'':'none'});
   if(b.dataset.publicFilter==='loop'||b.dataset.publicFilter==='mention')posts.innerHTML='<div class="empty">Ainda não há '+(b.dataset.publicFilter==='loop'?'Reels':'Menções')+' disponíveis neste perfil.</div>';
  }));
 }
 function addPublicInfo(){
  const root=$('publicProfile');if(!root||$('zyraPublicInfoDetails'))return;
  const city=$('publicCity')?.textContent||'Localização não indicada';
  const details=document.createElement('section');details.id='zyraPublicInfoDetails';details.className='zyra-reference-info';
  details.innerHTML='<h3>Dados pessoais</h3><div class="zyra-reference-row"><span class="ico">📍</span><span id="zyraPublicCityRef"></span></div>';
  details.querySelector('#zyraPublicCityRef').textContent=city;
  const extra=document.createElement('section');extra.className='zyra-reference-info';extra.innerHTML='<h3>Detalhes</h3><div class="zyra-reference-row"><span class="ico">☆</span><span>Perfil ZYRA</span></div><div class="zyra-reference-row"><span class="ico">◷</span><span id="zyraPublicPresenceRef"></span></div><div class="zyra-reference-row"><span class="ico">⌖</span><span id="zyraPublicLocationRef"></span></div>';
  extra.querySelector('#zyraPublicPresenceRef').textContent=$('publicPresence')?.textContent||'Presença indisponível';
  extra.querySelector('#zyraPublicLocationRef').textContent=city;
  const contact=document.createElement('section');contact.className='zyra-reference-info';contact.innerHTML='<button type="button" class="zyra-reference-contact" aria-expanded="false"><span>Informações de contacto</span><span>›</span></button><div class="zyra-reference-contact-content">As informações de contacto privadas não são apresentadas publicamente.</div>';
  contact.querySelector('button').addEventListener('click',function(){const box=contact.querySelector('.zyra-reference-contact-content');const open=box.classList.toggle('open');this.setAttribute('aria-expanded',String(open));this.lastElementChild.textContent=open?'⌄':'›'});
  const postsTitle=root.querySelector(':scope > .title');
  if(postsTitle){postsTitle.insertAdjacentElement('beforebegin',details);details.insertAdjacentElement('afterend',extra);extra.insertAdjacentElement('afterend',contact)}
  else root.append(details,extra,contact);
 }
 function refreshInfo(){
  const city=$('publicCity')?.textContent||'Localização não indicada';
  ['zyraPublicCityRef','zyraPublicLocationRef'].forEach(id=>{if($(id))$(id).textContent=city});
  if($('zyraPublicPresenceRef'))$('zyraPublicPresenceRef').textContent=$('publicPresence')?.textContent||'Presença indisponível';
 }
 const old=window.viewUserProfile;
 window.viewUserProfile=async function(id){
  const result=await old.call(this,id);
  makePublicTabs();addPublicInfo();refreshInfo();
  const pId=Number(id||0),own=Number(currentUser?.id||0);
  const actions=$('publicActions');
  if(actions&&pId!==own){
   const already=actions.querySelector('[data-zyra-friend-action]');
   if(!already){
    const btn=document.createElement('button');btn.type='button';btn.dataset.zyraFriendAction='1';btn.className='';btn.textContent='＋ Adicionar amigo';
    btn.addEventListener('click',async()=>{btn.disabled=true;try{const r=await socialRequest('/api/social/friend-request','POST',{user_id:pId});btn.textContent=r.accepted?'✓ Amigos':'✓ Pedido enviado';toast(r.accepted?'Agora são amigos.':'Pedido de amizade enviado.')}catch(e){toast(e.message);btn.disabled=false}});
    actions.appendChild(btn);
   }
   const message=actions.querySelector('button[onclick*="openChat"]');
   if(message)message.textContent='✉ Mensagem';
  }
  return result;
 };
 document.addEventListener('DOMContentLoaded',()=>{makePublicTabs();addPublicInfo()});
})();
</script>
</body></html>""", 1)
HTML = re.sub(r"<title>.*?</title>", "<title>ZYRA — V5.23.19</title>", HTML, count=1, flags=re.I)


# V5.23.20 — reconstrução estrutural dos perfis com base na referência visual.
# Reutiliza os IDs, dados e handlers existentes; não altera API nem SQLite.
_profile_markup = r"""
<section id="profile" class="screen zyra-profile-page">
  <div class="zyra-profile-hero">
    <div class="profilecover" id="profileCover"></div>
    <div class="profilehead">
      <button type="button" class="avatar avatarTap" id="profileAvatar" aria-label="Editar fotografia do perfil" onclick="editProfile()">C</button>
      <div class="zyra-profile-nameblock">
        <h2 id="profileName">Cris</h2>
        <div class="zyra-profile-meta"><span><b id="profileFriendCount">0</b> amigos</span><i>·</i><span><b id="profilePostCount">0</b> publicações</span><i>·</i><span><b id="profileEngagementCount">0</b> reações</span><i>·</i><span><b id="profileLoopCount">0</b> Loops</span></div>
      </div>
    </div>
  </div>
  <div class="zyra-profile-intro card">
    <div id="bioText" class="zyra-profile-bio">Criar, não só pensar.</div>
    <div class="zyra-profile-role"><span class="zyra-profile-symbol"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18M10 12v2h4v-2"/></svg></span><span>Membro da comunidade ZYRA</span><span class="zyra-profile-dot">·</span><span id="profileCitySummary">Localização não indicada</span></div>
    <div class="zyra-profile-mutual"><span>Conecta-te com a comunidade ZYRA</span></div>
    <div class="zyra-profile-actions">
      <button class="primary" type="button" onclick="editProfile()">✎ Editar perfil</button>
      <button type="button" onclick="shareProfile()">↗ Partilhar perfil</button>
    </div>
    <div class="zyra-profile-hidden-data" aria-hidden="true"><span id="profileAccountLabel">Membro ZYRA</span><span id="profileInfoVisibilitySummary">Público</span><span id="profileEmail"></span><span id="profileAccountId"></span><span id="profileVisibility"></span><span id="profileAudienceLabel"></span><span id="profileFriendRequestsLabel"></span></div>
  </div>
  <nav class="profiletabs zyra-profile-tabs" aria-label="Conteúdo do perfil">
    <button class="active" data-profile-filter="all" onclick="profileFilter('all',this)">Tudo</button>
    <button data-profile-filter="photo" onclick="profileFilter('photo',this)">Fotos</button>
    <button data-profile-filter="loop" onclick="profileFilter('loop',this)">Loops</button>
    <button data-profile-filter="mention" onclick="profileFilter('mention',this)">Menções</button>
  </nav>
  <section class="zyra-profile-info-card card"><h3>Dados pessoais</h3><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.6"/></svg></span><span id="profileCity">Luanda</span></div></section>
  <section class="zyra-profile-info-card card"><h3>Detalhes</h3><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2.8 2.8 5.7 6.3.9-4.55 4.45 1.08 6.28L12 17.2l-5.63 2.96 1.08-6.28L2.9 9.4l6.3-.9L12 2.8Z"/></svg></span><span>Perfil da comunidade ZYRA</span></div><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/><path d="M12 6.8v5.6l3.7 2.2"/></svg></span><span id="zyraOwnPresence">Presença da conta</span></div><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.6"/></svg></span><span id="zyraOwnLocation">Angola</span></div></section>
  <section class="zyra-profile-contact card"><button type="button" class="zyra-contact-toggle" aria-expanded="false"><span>Informações de contacto</span><b>›</b></button><div class="zyra-contact-content">Os teus dados de contacto e endereço de e-mail não são apresentados publicamente.</div></section>
  <div class="loop-create-row zyra-loop-tools"><span>Vídeos curtos da tua comunidade</span><button class="primary" onclick="openLoopPicker()">＋ Criar Loop</button><input id="loopFileInput" type="file" accept="video/mp4,video/webm,video/quicktime" hidden onchange="uploadLoop(this)"></div>
  <div id="profilePosts" class="empty">As tuas publicações aparecerão aqui.</div>
  <details class="card zyra-profile-settings"><summary>Definições do perfil</summary><div class="rowline"><span class="ico">✎</span><span><b>Informações pessoais</b><small class="small" style="display:block">Atualiza o teu nome, biografia, cidade e fotografias</small></span></div><div class="rowline"><span class="ico">◉</span><span style="flex:1"><b>Visibilidade das publicações</b><small class="small" style="display:block">Escolhe quem pode ver as tuas publicações</small></span><span class="small" id="profileAudienceLabelVisible">Público</span></div><button class="setting-row" style="width:100%" onclick="go('settings')"><span class="setting-icon">⚙</span><span><b>Mais definições e privacidade</b><small>Controla a tua conta e experiência</small></span><span class="chev">›</span></button></details>
</section>

<section id="publicProfile" class="screen zyra-profile-page zyra-public-profile">
  <div class="zyra-profile-toolbar"><button class="miniAction" type="button" onclick="returnFromPublicProfile()">‹</button><strong id="publicToolbarName">Perfil</strong><button type="button" aria-label="Pesquisar" onclick="go('search')">⌕</button><button type="button" aria-label="Mais opções" onclick="go('settings')">•••</button></div>
  <div class="zyra-profile-hero"><div class="profilecover" id="publicCover"></div><div class="profilehead"><div class="avatar" id="publicAvatar">Z</div><div class="zyra-profile-nameblock"><h2 id="publicName">Perfil</h2><div class="zyra-profile-meta"><span><b id="publicFriends">0</b> amigos</span><i>·</i><span><b id="zyraPublicPostCount">0</b> publicações</span><i>·</i><span id="publicPresence" class="zyra-public-presence">Offline</span></div></div></div></div>
  <div class="zyra-profile-intro card"><div id="publicBio" class="zyra-profile-bio">Ainda não adicionou uma biografia.</div><div class="zyra-profile-role"><span class="zyra-profile-symbol"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18M10 12v2h4v-2"/></svg></span><span id="publicMemberLabel">Membro da comunidade ZYRA</span><span class="zyra-profile-dot">·</span><span id="publicCity">Localização não indicada</span></div><div class="zyra-profile-mutual" id="zyraPublicMutual"><span>Comunidade ZYRA</span></div><div class="public-profile-actions zyra-profile-actions" id="publicActions"></div></div>
  <nav class="public-profile-tabs zyra-profile-tabs" aria-label="Publicações do perfil"><button type="button" class="active" data-public-filter="all">Tudo</button><button type="button" data-public-filter="photo">Fotos</button><button type="button" data-public-filter="loop">Loops</button><button type="button" data-public-filter="mention">Menções</button></nav>
  <section class="zyra-profile-info-card card"><h3>Dados pessoais</h3><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.6"/></svg></span><span id="zyraPublicCityDetail">Localização não indicada</span></div></section>
  <section class="zyra-profile-info-card card"><h3>Detalhes</h3><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2.8 2.8 5.7 6.3.9-4.55 4.45 1.08 6.28L12 17.2l-5.63 2.96 1.08-6.28L2.9 9.4l6.3-.9L12 2.8Z"/></svg></span><span>Perfil da comunidade ZYRA</span></div><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/><path d="M12 6.8v5.6l3.7 2.2"/></svg></span><span id="zyraPublicPresenceDetail">Presença indisponível</span></div><div class="zyra-profile-info-row"><span class="zyra-info-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.6"/></svg></span><span id="zyraPublicLocationDetail">Localização não indicada</span></div></section>
  <section class="zyra-profile-contact card"><button type="button" class="zyra-contact-toggle" aria-expanded="false"><span>Informações de contacto</span><b>›</b></button><div class="zyra-contact-content">As informações de contacto privadas não são apresentadas publicamente.</div></section>
  <h3 class="title zyra-public-posts-title">Publicações</h3><div id="publicPosts" class="empty">A carregar publicações...</div>
</section>
"""

# Remove camadas visuais/scripts de tentativas anteriores que se sobrepunham ao perfil real.
for _sid in ['zyra-profile-polish-v52312','zyra-profile-fix-v52313','zyra-profile-info-v52314','zyra-profile-reference-v52318','zyra-profile-reference-v52319']:
    HTML = re.sub(r'<style id=\"'+re.escape(_sid)+r'\">.*?</style>', '', HTML, count=1, flags=re.S)
for _sid in ['zyra-profile-reference-v52318','zyra-profile-reference-functionality-v52319']:
    HTML = re.sub(r'<script id=\"'+re.escape(_sid)+r'\">.*?</script>', '', HTML, count=1, flags=re.S)

# Substitui a marcação antiga dos dois perfis, mantendo todos os IDs que o código usa.
HTML, _profile_n1 = re.subn(r'<section id="profile" class="screen">.*?</section>(?=\s*<section id="publicProfile")', _profile_markup.split('\n\n<section id="publicProfile"')[0].strip(), HTML, count=1, flags=re.S)
HTML, _profile_n2 = re.subn(r'<section id="publicProfile" class="screen">.*?</section>(?=\s*<section id="search")', '<section id="publicProfile"'+_profile_markup.split('<section id="publicProfile"',1)[1].split('</section>\n"""',1)[0]+'</section>', HTML, count=1, flags=re.S)
if _profile_n1 != 1 or _profile_n2 != 1:
    raise RuntimeError(f'Não foi possível substituir os perfis existentes: own={_profile_n1}, public={_profile_n2}')

HTML = HTML.replace('</body></html>', r"""
<style id="zyra-profile-reference-v52320">
/* Perfil reconstruído com proporções próximas da imagem de referência. */
.zyra-profile-page{padding:0 12px 28px!important;max-width:700px;margin:0 auto}
.zyra-profile-toolbar{height:54px;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 3px;color:#fff}
.zyra-profile-toolbar button{border:0;background:transparent;color:inherit;font-size:25px;min-width:35px;padding:4px}
.zyra-profile-toolbar strong{font-size:19px;flex:1;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.zyra-profile-hero{position:relative;margin:0 -12px 0;padding:0 0 0}
.zyra-profile-hero .profilecover{height:clamp(135px,34vw,230px)!important;min-height:135px!important;max-height:230px!important;margin:0!important;border:0!important;border-radius:0!important;position:relative;overflow:hidden;background-color:#311044;background-image:linear-gradient(125deg,#210a36 0%,#7416a9 55%,#c326b7 100%);background-size:cover;background-position:center;box-shadow:none!important}
.zyra-profile-hero .profilecover:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,#08030a00 65%,#08030a44);pointer-events:none}
.zyra-profile-hero .profilehead{position:relative!important;z-index:2;display:flex!important;align-items:flex-end!important;gap:14px!important;margin-top:-67px!important;padding:0 16px 12px!important;min-width:0}
.zyra-profile-hero .profilehead .avatar{width:116px!important;height:116px!important;flex:0 0 116px!important;border:4px solid #13091d!important;border-radius:50%!important;box-shadow:0 0 0 3px #9e20f5,0 0 13px #d52bff66!important;background:#25112f!important;overflow:hidden!important;padding:0!important}
.zyra-profile-hero .profilehead .avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}
.zyra-profile-nameblock{min-width:0;flex:1;padding:0 0 8px!important}
.zyra-profile-nameblock h2{margin:0 0 8px!important;font-size:clamp(25px,6vw,32px)!important;line-height:1.08!important;font-weight:850!important;overflow-wrap:anywhere}
.zyra-profile-meta{display:flex;align-items:center;flex-wrap:wrap;gap:5px;color:#e4d6ed;font-size:13px;line-height:1.45}
.zyra-profile-meta b{color:#d74bff;font-weight:850}.zyra-profile-meta i{font-style:normal;color:#a98bbd}
.zyra-profile-intro.card{margin:8px 0 14px!important;padding:17px 16px 16px!important;border:1px solid #4b285e!important;border-radius:20px!important;background:linear-gradient(145deg,#1c1028,#160b20)!important;box-shadow:0 5px 17px #0003!important}
.zyra-profile-bio{font-size:16px;line-height:1.5;margin-bottom:11px;overflow-wrap:anywhere}
.zyra-profile-role{display:flex;align-items:center;flex-wrap:wrap;gap:9px;color:#d5c2e1;font-size:14px;line-height:1.5}
.zyra-profile-symbol{font-size:22px;color:#c32aff}.zyra-profile-dot{color:#b88acb}
.zyra-profile-mutual{display:flex;align-items:center;gap:11px;margin:13px 0 15px;font-size:13px;color:#e4d8eb;line-height:1.4}
.zyra-mutual-bubbles{display:flex;padding-left:2px}.zyra-mutual-bubbles i{width:34px;height:34px;border-radius:50%;border:2px solid #1a0d25;background:linear-gradient(135deg,#9a2aff,#e735c8);margin-left:-4px}.zyra-mutual-bubbles i:first-child{margin-left:0}.zyra-mutual-bubbles i:nth-child(2){background:linear-gradient(135deg,#e7a24d,#8d2bb4)}.zyra-mutual-bubbles i:nth-child(3){background:linear-gradient(135deg,#6b9edb,#d32cae)}
.zyra-profile-actions,.public-profile-actions{display:grid!important;grid-template-columns:1fr 1fr!important;gap:10px!important;margin:14px 0 0!important}
.zyra-profile-actions button,.public-profile-actions button{min-width:0!important;min-height:49px!important;border-radius:13px!important;padding:10px 8px!important;font-size:15px!important;font-weight:800!important;background:#291633!important;border:1px solid #652783!important;color:#fff!important;white-space:normal!important}
.zyra-profile-actions button:first-child,.public-profile-actions button:first-child{background:linear-gradient(100deg,#8317f5,#d51fc6)!important;border:0!important;box-shadow:0 4px 13px #9b1bdf33!important}
.zyra-profile-tabs{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:2px!important;overflow-x:auto!important;scrollbar-width:none;margin:14px 0 16px!important;padding:4px!important;border:1px solid #54216f!important;border-radius:15px!important;background:#100818!important}
.zyra-profile-tabs::-webkit-scrollbar{display:none}.zyra-profile-tabs button{flex:1 0 auto!important;min-height:44px!important;padding:9px 13px!important;border:0!important;border-radius:12px!important;background:transparent!important;color:#e7d9ef!important;font-size:14px!important;font-weight:700!important;white-space:nowrap}
.zyra-profile-tabs button.active{background:linear-gradient(100deg,#7214dc,#b51ac7)!important;color:#fff!important;box-shadow:0 2px 9px #a21be744!important}
.zyra-profile-info-card.card,.zyra-profile-contact.card{margin:12px 0!important;padding:17px 16px!important;border:1px solid #57236f!important;border-radius:19px!important;background:linear-gradient(145deg,#1b0e29,#13091d)!important;box-shadow:none!important}
.zyra-profile-info-card h3{font-size:18px!important;font-weight:800!important;margin:0 0 12px!important}
.zyra-profile-info-row{display:flex;align-items:center;gap:15px;min-height:42px;padding:5px 0;color:#f0e7f5;font-size:15px}
.zyra-info-icon{width:32px;flex:0 0 32px;text-align:center;font-size:25px;font-weight:700;color:#d344ff}
.zyra-contact-toggle{width:100%;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:2px 0;border:0;background:transparent;color:#fff;text-align:left;font-size:17px;font-weight:800}
.zyra-contact-toggle b{font-size:27px;font-weight:400;color:#e4c5f5}.zyra-contact-content{display:none;padding:12px 0 2px;color:#d3c1df;font-size:13px;line-height:1.5}.zyra-contact-content.open{display:block}
.zyra-loop-tools{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin:12px 0!important;padding:11px!important;border:1px solid #4b285e;border-radius:14px;background:#1a0f25}.zyra-loop-tools button{min-height:39px;border-radius:11px}
#profilePosts,#publicPosts{margin:12px 0 20px;min-width:0}.zyra-profile-settings{margin:16px 0!important}.zyra-profile-settings summary{font-weight:750;cursor:pointer}.zyra-profile-hidden-data{display:none!important}
.zyra-public-presence{display:inline-flex;align-items:center;gap:5px}.zyra-public-presence:before{content:"";width:8px;height:8px;border-radius:50%;background:#23d18b;display:inline-block}
.zyra-public-posts-title{font-size:18px!important;margin:18px 3px 10px!important}
body.zyra-light .zyra-profile-intro.card,body.zyra-light .zyra-profile-info-card.card,body.zyra-light .zyra-profile-contact.card{background:linear-gradient(145deg,#fff,#f7effc)!important;color:#281533!important;border-color:#dfc8eb!important}
body.zyra-light .zyra-profile-role,body.zyra-light .zyra-profile-info-row,body.zyra-light .zyra-contact-content{color:#493657}
body.zyra-light .zyra-contact-toggle{color:#281533}
@media(max-width:390px){.zyra-profile-hero .profilehead{gap:11px!important;padding-left:13px!important;padding-right:12px!important}.zyra-profile-hero .profilehead .avatar{width:100px!important;height:100px!important;flex-basis:100px!important}.zyra-profile-meta{font-size:12px;gap:4px}.zyra-profile-intro.card,.zyra-profile-info-card.card,.zyra-profile-contact.card{padding:15px 14px!important}.zyra-profile-actions button,.public-profile-actions button{font-size:13px!important}.zyra-profile-tabs button{font-size:13px!important;padding:8px 10px!important}}
</style>
<script id="zyra-profile-reference-behavior-v52320">
(function(){
 const $=id=>document.getElementById(id);
 function bindContactToggles(){document.querySelectorAll('.zyra-contact-toggle').forEach(btn=>{if(btn.dataset.bound)return;btn.dataset.bound='1';btn.addEventListener('click',()=>{const box=btn.parentElement.querySelector('.zyra-contact-content');if(!box)return;const open=box.classList.toggle('open');btn.setAttribute('aria-expanded',String(open));const arrow=btn.querySelector('b');if(arrow)arrow.textContent=open?'⌄':'›'})})}
 function syncOwn(){
  const city=$('profileCity');if($('profileCitySummary'))$('profileCitySummary').textContent=(city?.textContent||'📍 Localização não indicada').replace(/^📍\s*/,'');
  if($('zyraOwnLocation'))$('zyraOwnLocation').textContent=(city?.textContent||'Luanda').replace(/^📍\s*/,'');
  if($('zyraOwnPresence'))$('zyraOwnPresence').textContent='Disponível na comunidade ZYRA';
  const settings=$('profileAudienceLabelVisible');if(settings&&$('profileAudienceLabel'))settings.textContent=$('profileAudienceLabel').textContent;
 }
 function syncPublic(){
  const name=$('publicName')?.textContent||'Perfil';if($('publicToolbarName'))$('publicToolbarName').textContent=name;
  const city=$('publicCity')?.textContent||'Localização não indicada';if($('zyraPublicCityDetail'))$('zyraPublicCityDetail').textContent=city;if($('zyraPublicLocationDetail'))$('zyraPublicLocationDetail').textContent=city;
  const pres=$('publicPresence')?.textContent?.trim()||'Presença indisponível';if($('zyraPublicPresenceDetail'))$('zyraPublicPresenceDetail').textContent=pres;
  const count=$('publicPosts')?.querySelectorAll('.post').length||0;if($('zyraPublicPostCount'))$('zyraPublicPostCount').textContent=String(count);
 }
 function bindPublicTabs(){
  const nav=document.querySelector('#publicProfile .public-profile-tabs');if(!nav||nav.dataset.bound)return;nav.dataset.bound='1';
  nav.querySelectorAll('button').forEach(btn=>btn.addEventListener('click',()=>{
   nav.querySelectorAll('button').forEach(b=>b.classList.toggle('active',b===btn));const kind=btn.dataset.publicFilter,posts=$('publicPosts');if(!posts)return;
   if(kind==='all'){posts.querySelectorAll('.post').forEach(p=>p.style.display='');return}
   if(kind==='photo'){posts.querySelectorAll('.post').forEach(p=>p.style.display=p.querySelector('img.postimg, .postimg')?'':'none');return}
   if(kind==='loop'){posts.querySelectorAll('.post').forEach(p=>p.style.display=/loop|vídeo|video/i.test(p.innerText)?'':'none');return}
   posts.innerHTML='<div class="empty">Ainda não há menções disponíveis neste perfil.</div>';
  }));
 }
 const oldUpdate=window.updateProfile;
 if(typeof oldUpdate==='function')window.updateProfile=function(){const r=oldUpdate.apply(this,arguments);const city=$('profileCity');if(city)city.textContent=(city.textContent||'').replace(/^📍\s*/,'');syncOwn();bindContactToggles();return r};
 const oldProfileFilter=window.profileFilter;
 if(typeof oldProfileFilter==='function')window.profileFilter=function(kind,button){
  if(kind==='mention'){activeProfileFilter='mention';document.querySelectorAll('#profile [data-profile-filter]').forEach(el=>el.classList.toggle('active',el===button));const posts=$('profilePosts');if(posts){posts.className='empty';posts.textContent='Ainda não tens publicações em que foste mencionado.'}return}
  return oldProfileFilter.apply(this,arguments);
 };
 const oldView=window.viewUserProfile;
 if(typeof oldView==='function')window.viewUserProfile=async function(){const r=await oldView.apply(this,arguments);
  if(!$('publicProfile')?.classList.contains('active'))return r;
  const actions=$('publicActions');
  if(actions){
   const own=!!actions.querySelector('button[onclick*=\"go\"]');
   if(!own){
    const chat=actions.querySelector('button[onclick*=\"openChat\"]');
    actions.replaceChildren();
    const msg=document.createElement('button');msg.type='button';msg.className='primary';msg.textContent='✉ Mensagem';
    if(chat){const target=Number(window.zyraViewedProfileId||0);const name=$('publicName')?.textContent||'Conversa';msg.addEventListener('click',()=>window.openChat?.(target,name))}else{msg.addEventListener('click',()=>toast('Torna-te amigo desta pessoa para poderes enviar mensagens.'))}
    actions.appendChild(msg);
    const follow=document.createElement('button');follow.type='button';follow.textContent=chat?'✓ Amigos':'＋ Seguir';
    if(chat){follow.disabled=true;follow.style.opacity='.8'}else{follow.addEventListener('click',async()=>{follow.disabled=true;try{await sendFriendRequest(Number(window.zyraViewedProfileId||0));follow.textContent='✓ Pedido enviado'}catch(e){follow.disabled=false}})}
    actions.appendChild(follow);
   }
  }
  syncPublic();bindPublicTabs();bindContactToggles();return r};
 document.addEventListener('DOMContentLoaded',()=>{syncOwn();syncPublic();bindPublicTabs();bindContactToggles()});
 bindContactToggles();syncOwn();
})();
</script>
</body></html>""", 1)
HTML = HTML.replace("names.map(([k,n],i=>", "names.map(([k,n],i)=>")
HTML = re.sub(r'<title>.*?</title>', '<title>ZYRA — V5.23.21</title>', HTML, count=1, flags=re.I)


# ZYRA V5.23.22 — ações de amizade, lista de amigos, SMS Messenger e classificação visual.
# Usa os endpoints e os dados de perfil/amigos já existentes; não altera o esquema SQLite.
HTML = HTML.replace('<title>ZYRA — V5.23.21</title>', '<title>ZYRA — V5.23.23</title>', 1)
HTML = HTML.replace('ZYRA V5.23.21 iniciada', 'ZYRA V5.23.22 iniciada', 1)
HTML = HTML.replace('<span><b id="profileFriendCount">0</b> amigos</span>', '<button type="button" class="zyra-friend-count" onclick="openProfileFriends(currentUser?.id)" aria-label="Ver lista de amigos"><b id="profileFriendCount">0</b> amigos</button>', 1)
HTML = HTML.replace('<span><b id="publicFriends">0</b> amigos</span>', '<button type="button" class="zyra-friend-count" onclick="openProfileFriends(window.zyraViewedProfileId)" aria-label="Ver lista de amigos"><b id="publicFriends">0</b> amigos</button>', 1)
HTML = HTML.replace('</body></html>', r"""
<style id="zyra-profile-actions-v52322">
.zyra-friend-count{appearance:none;border:0;background:transparent;color:inherit;padding:0;font:inherit;cursor:pointer;text-align:left}
.zyra-friend-count b{color:#d946ff;font-weight:850}
#publicActions{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px!important}
#publicActions button{width:100%;min-width:0!important;min-height:50px!important;border-radius:13px!important;font-size:15px!important;font-weight:800!important;display:flex;align-items:center;justify-content:center;gap:8px;padding:10px 8px!important}
#publicActions .zyra-reference-message-btn{background:linear-gradient(105deg,#801bff,#d51fc9)!important;border:1px solid #a72cff!important;color:#fff!important;box-shadow:0 4px 14px #8b20ff35}
#publicActions .zyra-reference-add-btn{background:#24132f!important;border:1px solid #75259a!important;color:#fff!important}
#publicActions .zyra-reference-add-btn.is-friend{background:#291b35!important;border-color:#57386a!important;color:#d8c5e7!important}
#publicActions .zyra-reference-message-btn svg{width:23px;height:23px;display:block;flex:0 0 auto}
.zyra-rating-row{display:flex;align-items:center;gap:13px;padding:10px 2px;color:#f1e5f8;font-size:14px;line-height:1.4}
.zyra-rating-row .zyra-rating-icon{width:32px;flex:0 0 32px;color:#d34cff;display:grid;place-items:center}
.zyra-rating-row .zyra-rating-icon svg{width:29px;height:29px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
body.zyra-light .zyra-rating-row{color:#493657}
@media(max-width:360px){#publicActions button{font-size:13px!important;gap:5px;padding:9px 5px!important}}
</style>
<script id="zyra-profile-actions-v52322">
(function(){
  const $=id=>document.getElementById(id);
  const messengerIcon='<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" d="M12 2.2C6.25 2.2 1.6 6.42 1.6 11.62c0 2.92 1.45 5.53 3.72 7.22v3.03l3.4-1.86c1.03.28 2.13.43 3.28.43 5.75 0 10.4-4.22 10.4-9.42S17.75 2.2 12 2.2Z"/><path fill="#7f20dc" stroke="none" d="m6.7 14.55 4.15-4.42 2.18 2.18 4.27-2.18-4.14 4.42-2.2-2.18-4.26 2.18Z"/></svg>';
  function addRatingRow(root){
    if(!root||root.querySelector('.zyra-rating-row'))return;
    const cards=root.querySelectorAll('.zyra-profile-info-card');
    const details=cards[1];if(!details)return;
    const row=document.createElement('div');row.className='zyra-rating-row';
    row.innerHTML='<span class="zyra-rating-icon"><svg viewBox="0 0 24 24"><path d="m12 2.6 2.9 5.85 6.45.94-4.67 4.55 1.1 6.43L12 17.35l-5.78 3.02 1.1-6.43-4.67-4.55 6.45-.94L12 2.6Z"/></svg></span><span>Sem classificação ainda (0 avaliações)</span>';
    const first=details.querySelector('.zyra-profile-info-row');
    if(first)details.insertBefore(row,first);else details.appendChild(row);
  }
  function makeCountClickable(){
    const own=$('profileFriendCount');
    if(own&&own.parentElement?.tagName!=='BUTTON'){
      const b=document.createElement('button');b.type='button';b.className='zyra-friend-count';b.setAttribute('aria-label','Ver lista de amigos');
      own.parentElement.replaceWith(b);b.append(own,document.createTextNode(' amigos'));b.addEventListener('click',()=>window.openProfileFriends?.(Number(window.currentUser?.id||0)));
    }
    const pub=$('publicFriends');
    if(pub&&pub.parentElement?.tagName!=='BUTTON'){
      const b=document.createElement('button');b.type='button';b.className='zyra-friend-count';b.setAttribute('aria-label','Ver lista de amigos');
      pub.parentElement.replaceWith(b);b.append(pub,document.createTextNode(' amigos'));b.addEventListener('click',()=>window.openProfileFriends?.(Number(window.zyraViewedProfileId||0)));
    }
  }
  const requestCore=window.socialRequest;
  if(typeof requestCore==='function'){
    window.socialRequest=async function(url){
      const result=await requestCore.apply(this,arguments);
      if(typeof url==='string'&&url.indexOf('/api/social/profile?')===0&&result?.profile){
        window.zyraLastViewedProfile=result.profile;
        window.zyraLastViewedProfileId=Number(result.profile.id||0);
      }
      return result;
    };
  }
  const viewCore=window.viewUserProfile;
  if(typeof viewCore==='function'){
    window.viewUserProfile=async function(id){
      const target=Number(id||0),own=Number(window.currentUser?.id||0);
      const result=await viewCore.apply(this,arguments);
      if(target>0&&target!==own){
        const p=window.zyraLastViewedProfile&&Number(window.zyraLastViewedProfile.id)===target?window.zyraLastViewedProfile:null;
        const actions=$('publicActions');
        if(actions){
          actions.replaceChildren();
          const msg=document.createElement('button');msg.type='button';msg.className='zyra-reference-message-btn';msg.innerHTML=messengerIcon+'<span>Mensagem</span>';
          msg.addEventListener('click',()=>{
            if(p&&!p.is_friend){if(typeof window.toast==='function')window.toast('Adiciona esta pessoa como amiga para iniciar uma conversa.');return;}
            window.openChat?.(target,$('publicName')?.textContent||'Conversa');
          });
          actions.appendChild(msg);
          const add=document.createElement('button');add.type='button';add.className='zyra-reference-add-btn';
          if(p?.is_friend){add.classList.add('is-friend');add.textContent='✓ Amigos';add.disabled=true;}
          else{
            add.textContent='＋ Adicionar amigo';
            add.addEventListener('click',async()=>{
              add.disabled=true;
              try{
                const r=await window.socialRequest('/api/social/friend-request','POST',{user_id:target});
                if(r.accepted){add.textContent='✓ Amigos';add.classList.add('is-friend');if(window.zyraLastViewedProfile)window.zyraLastViewedProfile.is_friend=true;}
                else add.textContent='✓ Pedido enviado';
                if(typeof window.toast==='function')window.toast(r.accepted?'Agora são amigos.':'Pedido de amizade enviado.');
              }catch(e){add.disabled=false;if(typeof window.toast==='function')window.toast(e.message||'Não foi possível enviar o pedido.');}
            });
          }
          actions.appendChild(add);
        }
      }
      makeCountClickable();addRatingRow($('publicProfile'));addRatingRow($('profile'));
      return result;
    };
  }
  document.addEventListener('DOMContentLoaded',()=>{makeCountClickable();addRatingRow($('publicProfile'));addRatingRow($('profile'))});
  const ownRender=window.renderProfile;
  if(typeof ownRender==='function')window.renderProfile=function(){const r=ownRender.apply(this,arguments);makeCountClickable();addRatingRow($('profile'));return r};
})();
</script>
</body></html>""", 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.23</title>', HTML, count=1, flags=re.I)


# ZYRA V5.23.23 — editor completo de perfil por secções.
# Os campos adicionais são guardados no estado JSON existente do utilizador.
_ZYRA_EDITOR_CSS = r"""
<style>
#editModal .modal{width:min(760px,96vw);max-height:90dvh;overflow:auto;padding:0;border-radius:24px}
#editModal .zyra-editor-head{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:14px;padding:17px 20px;background:#13091b;border-bottom:1px solid #48245d}
#editModal .zyra-editor-head h2{margin:0;font-size:22px;flex:1}
#editModal .zyra-editor-head button{border:0;background:transparent;color:#fff;font-size:26px;padding:4px 8px}
#editModal .zyra-editor-body{padding:14px 18px 22px}
#editModal .zyra-editor-section{border:1px solid #432052;border-radius:16px;margin:10px 0;background:rgba(40,20,52,.58);overflow:hidden}
#editModal .zyra-editor-section summary{list-style:none;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:16px;font-weight:800;font-size:17px;cursor:pointer}
#editModal .zyra-editor-section summary::-webkit-details-marker{display:none}
#editModal .zyra-editor-section summary:after{content:'⌄';color:#d45aff;font-size:23px}
#editModal .zyra-editor-section[open] summary:after{content:'⌃'}
#editModal .zyra-editor-fields{padding:0 14px 15px;display:grid;grid-template-columns:1fr;gap:12px}
#editModal .zyra-editor-field{display:grid;gap:6px;min-width:0}
#editModal .zyra-editor-field label{font-size:14px;font-weight:700;color:#eee}
#editModal .zyra-editor-field input,#editModal .zyra-editor-field textarea,#editModal .zyra-editor-field select{width:100%;box-sizing:border-box;background:#100817;border:1px solid #513064;border-radius:12px;color:#fff;padding:12px 13px;font:inherit;min-width:0}
#editModal .zyra-editor-field textarea{min-height:76px;resize:vertical}
#editModal .zyra-editor-field input[type=file]{font-size:14px}
#editModal .zyra-editor-privacy{display:flex;align-items:center;gap:10px;padding:0 14px 14px;color:#cbb8d9;font-size:13px}
#editModal .zyra-editor-privacy select{background:#100817;color:#fff;border:1px solid #513064;border-radius:9px;padding:7px}
#editModal .zyra-editor-actions{position:sticky;bottom:0;display:flex;gap:10px;padding:13px 18px;background:#13091b;border-top:1px solid #48245d}
#editModal .zyra-editor-actions button{flex:1;min-height:48px}
#editModal .zyra-editor-note{color:#bda9c9;font-size:12px;line-height:1.45;padding:0 2px 8px}
@media(min-width:600px){#editModal .zyra-editor-fields{grid-template-columns:1fr 1fr}#editModal .zyra-editor-field.wide{grid-column:1/-1}}
@media(max-width:420px){#editModal .modal{width:100vw;max-height:94dvh;border-radius:22px 22px 0 0}#editModal .zyra-editor-body{padding:10px 12px 18px}}
\n/* Conversa em foco: remove Notas dos amigos e liberta espaço para escrever */\n#messages.chat-open .chat-notes-heading,#messages.chat-open #chatNotesRail,#messages.chat-open #chatList{display:none!important}\n#messages.chat-open{height:calc(100dvh - 220px);min-height:300px;display:flex!important;flex-direction:column;overflow:hidden}\n#messages.chat-open #chatThread{display:flex!important;flex:1 1 auto;flex-direction:column;min-height:0;height:100%;overflow:hidden}\n#messages.chat-open .chatHead{flex:0 0 auto}\n#messages.chat-open .messageList{flex:1 1 auto;height:auto;min-height:0;max-height:none;overflow-y:auto;overscroll-behavior:contain}\n#messages.chat-open .sendMessage{flex:0 0 auto;position:sticky;bottom:0;background:#160d20;padding-bottom:max(9px,env(safe-area-inset-bottom))}\n.bottom.chat-hidden{display:none!important}\n@media(max-width:650px){#messages.chat-open{height:calc(100dvh - 205px);padding-bottom:8px}#messages.chat-open .sendMessage .field{font-size:16px}}\n</style>
"""
_ZYRA_EDITOR_JS = r"""
<script>
(function(){
  const modal=document.getElementById('editModal');
  if(!modal)return;
  const oldSave=window.saveProfile;
  const oldCancel=window.cancelProfileEdit;
  const oldEdit=window.editProfile;
  const groups=[
    {id:'category',title:'Categoria',fields:[
      ['category','Categoria profissional','text','Ex.: Criador de conteúdo digital']
    ]},
    {id:'personal',title:'Dados pessoais',fields:[
      ['currentCity','Cidade atual','text'],['hometown','Cidade natal','text'],['birthday','Data de nascimento','date'],
      ['relationship','Status de relacionamento','text'],['family','Família','textarea'],['gender','Género','text'],['languages','Idiomas','text']
    ]},
    {id:'highlights',title:'Destaques',fields:[
      ['highlights','Destaques / histórias','textarea','Descreve os destaques que queres apresentar']
    ]},
    {id:'links',title:'Links',fields:[
      ['websites','Sites, blogs e portfólios','textarea','Coloca um link por linha']
    ]},
    {id:'communities',title:'Comunidades',fields:[
      ['communities','Grupos e comunidades','textarea','Grupos de que fazes parte']
    ]},
    {id:'offers',title:'Ofertas',fields:[
      ['offers','Promoções ou links de afiliados','textarea','Adiciona ofertas e links']
    ]},
    {id:'work',title:'Trabalho',fields:[
      ['work','Experiência profissional','textarea','Cargo, empresa e período']
    ]},
    {id:'education',title:'Educação',fields:[
      ['education','Instituição de ensino','textarea','Escola, curso e período']
    ]},
    {id:'hobbies',title:'Hobbies',fields:[
      ['hobbies','Hobbies','textarea','Ex.: leitura, fotografia, programação']
    ]},
    {id:'interests',title:'Interesses',fields:[
      ['music','Música','textarea','Artistas e músicas favoritas'],['tv','Programas de TV','textarea'],
      ['movies','Filmes','textarea'],['games','Jogos','textarea'],['sports','Times desportivos e atletas','textarea']
    ]},
    {id:'travel',title:'Viagem',fields:[
      ['places','Locais','textarea','Lugares visitados ou que gostarias de visitar']
    ]},
    {id:'contact',title:'Informações de contacto',fields:[
      ['socialLinks','Redes sociais','textarea','Adiciona os teus perfis e links'],['phone','Telefone','text'],
      ['email','Email','email'],['mediaKit','Kit de mídia','text','Link do teu kit de mídia']
    ]},
    {id:'badges',title:'Selos',fields:[
      ['badges','Selos e reconhecimentos','textarea','Conquistas e reconhecimentos']
    ]}
  ];
  const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function renderEditor(){
    const d=data.profileDetails||{};
    const privacy=data.profilePrivacy||{};
    let html='<div class="zyra-editor-head"><button type="button" aria-label="Voltar" id="zyraEditorBack">‹</button><h2>Editar perfil</h2><span style="width:28px"></span></div><div class="zyra-editor-body"><p class="zyra-editor-note">Completa as secções que quiseres. Os campos vazios não aparecem como informação no teu perfil. Escolhe a visibilidade de cada secção.</p>';
    html+='<details class="zyra-editor-section" open><summary>Apresentação</summary><div class="zyra-editor-fields">';
    html+='<div class="zyra-editor-field"><label for="editName">Nome</label><input id="editName" maxlength="60"></div>';
    html+='<div class="zyra-editor-field"><label for="editCity">Cidade (resumo)</label><input id="editCity"></div>';
    html+='<div class="zyra-editor-field wide"><label for="editBio">Bio</label><textarea id="editBio" maxlength="500"></textarea></div>';
    html+='<div class="zyra-editor-field wide"><label for="zyra-edit-fixedDetails">Detalhes fixados</label><input id="zyra-edit-fixedDetails" placeholder="Ex.: Criador de conteúdo digital · Instagram"></div>';
    html+='<div class="zyra-editor-field"><label for="editAvatar">Foto de perfil</label><input id="editAvatar" type="file" accept="image/*"></div>';
    html+='<div class="zyra-editor-field"><label for="editCover">Imagem de capa</label><input id="editCover" type="file" accept="image/*"></div></div><div class="zyra-editor-privacy"><span>Visibilidade:</span><select id="zyra-privacy-presentation"><option value="public">Público</option><option value="friends">Amigos</option><option value="private">Somente eu</option></select></div></details>';
    for(const g of groups){
      html+='<details class="zyra-editor-section"><summary>'+esc(g.title)+'</summary><div class="zyra-editor-fields">';
      for(const f of g.fields){
        const [key,label,type='text',placeholder=''] = f;
        const value=key==='bio'?(data.bio||''):(d[key]||'');
        const wide=(type==='textarea'||key==='fixedDetails'||key==='websites'||key==='socialLinks');
        html+='<div class="zyra-editor-field '+(wide?'wide':'')+'"><label for="zyra-edit-'+key+'">'+esc(label)+'</label>';
        if(type==='textarea')html+='<textarea id="zyra-edit-'+key+'" placeholder="'+esc(placeholder)+'">'+esc(value)+'</textarea>';
        else html+='<input id="zyra-edit-'+key+'" type="'+esc(type)+'" value="'+esc(value)+'" placeholder="'+esc(placeholder)+'">';
        html+='</div>';
      }
      html+='</div><div class="zyra-editor-privacy"><span>Visibilidade:</span><select id="zyra-privacy-'+g.id+'"><option value="public" '+((privacy[g.id]||'public')==='public'?'selected':'')+'>Público</option><option value="friends" '+(privacy[g.id]==='friends'?'selected':'')+'>Amigos</option><option value="private" '+(privacy[g.id]==='private'?'selected':'')+'>Somente eu</option></select></div></details>';
    }
    html+='</div><div class="zyra-editor-actions"><button type="button" id="zyraEditorCancel">Cancelar</button><button type="button" class="primary" id="zyraEditorSave">Guardar alterações</button></div>';
    const box=modal.querySelector('.modal');
    if(box)box.innerHTML=html;
    const set=(id,v)=>{const el=document.getElementById(id);if(el)el.value=v||''};
    set('editName',data.name);set('editBio',data.bio);set('editCity',data.city);
    set('zyra-edit-fixedDetails',d.fixedDetails);
    const presentationPrivacy=document.getElementById('zyra-privacy-presentation');
    if(presentationPrivacy)presentationPrivacy.value=privacy.presentation||'public';
    document.getElementById('zyraEditorBack')?.addEventListener('click',()=>window.cancelProfileEdit());
    document.getElementById('zyraEditorCancel')?.addEventListener('click',()=>window.cancelProfileEdit());
    document.getElementById('zyraEditorSave')?.addEventListener('click',()=>window.saveProfile());
  }
  window.editProfile=function(){
    data.profileDetails=data.profileDetails||{};
    data.profilePrivacy=data.profilePrivacy||{};
    renderEditor();
    modal.classList.add('show');
  };
  window.saveProfile=async function(){
    const name=document.getElementById('editName')?.value.trim()||'';
    if(name.length<2||name.length>60){toast('O nome deve ter entre 2 e 60 caracteres.');return}
    const details={...(data.profileDetails||{})};
    for(const g of groups)for(const f of g.fields){
      const key=f[0],el=document.getElementById('zyra-edit-'+key);
      if(el)details[key]=el.value.trim();
    }
    const privacy={...(data.profilePrivacy||{})};
    const presentationPrivacy=document.getElementById('zyra-privacy-presentation');
    if(presentationPrivacy)privacy.presentation=presentationPrivacy.value;
    const fixedDetails=document.getElementById('zyra-edit-fixedDetails');
    if(fixedDetails)details.fixedDetails=fixedDetails.value.trim();
    for(const g of groups){const el=document.getElementById('zyra-privacy-'+g.id);if(el)privacy[g.id]=el.value}
    data.profileDetails=details;data.profilePrivacy=privacy;
    if(typeof oldSave==='function')await oldSave.call(window);
  };
  window.cancelProfileEdit=async function(){
    if(typeof oldCancel==='function')return oldCancel.call(window);
    modal.classList.remove('show');
  };
})();
</script>
"""


# ZYRA V5.23.25 — correção funcional do foco da conversa e teclado móvel.
_ZYRA_CHAT_FOCUS_FIX = r"""
<style>
#messages.chat-open{position:fixed!important;z-index:18!important;top:var(--zyra-chat-top,150px)!important;bottom:var(--zyra-keyboard-height,0px)!important;left:0!important;right:0!important;width:min(100%,760px)!important;height:auto!important;min-height:0!important;margin:0 auto!important;padding:8px 12px 6px!important;display:flex!important;flex-direction:column!important;overflow:hidden!important;background:#08040e!important}
#messages.chat-open .chat-topline,#messages.chat-open .chat-notes-heading,#messages.chat-open #chatNotesRail,#messages.chat-open #chatList{display:none!important}
#messages.chat-open #chatThread{display:flex!important;flex:1 1 auto!important;flex-direction:column!important;width:100%!important;height:100%!important;min-height:0!important;overflow:hidden!important;margin:0!important}
#messages.chat-open #chatThread .chatHead{flex:0 0 auto!important}
#messages.chat-open #chatThread .messageList{flex:1 1 auto!important;height:auto!important;min-height:0!important;max-height:none!important;overflow-y:auto!important;overscroll-behavior:contain!important;padding-bottom:12px!important}
#messages.chat-open #chatThread .sendMessage{position:relative!important;inset:auto!important;flex:0 0 auto!important;display:flex!important;align-items:center!important;gap:7px!important;width:100%!important;margin:0!important;padding:8px 5px!important;background:#160d20!important;border-top:1px solid #49235f!important;z-index:4!important}
#messages.chat-open #chatThread #messageInput{display:block!important;visibility:visible!important;opacity:1!important;min-width:0!important;flex:1 1 0!important;width:1%!important;height:46px!important;min-height:46px!important;margin:0!important;font-size:16px!important;line-height:1.25!important;-webkit-user-select:text!important;user-select:text!important}
#messages.chat-open #messageImagePreview{flex:0 0 auto!important}
.bottom.zyra-chat-hidden{display:none!important}
body.zyra-chat-active{overflow:hidden!important;padding-bottom:0!important}
@media(max-width:650px){#messages.chat-open{padding:5px 8px 4px!important}#messages.chat-open #chatThread .sendMessage .miniAction,#messages.chat-open #chatThread .sendMessage .primary{flex:0 0 42px!important;width:42px!important;min-width:42px!important;height:42px!important;padding:0!important}}
</style>
<script>
(function(){
 if(window.__zyraChatFocusFix52325)return;window.__zyraChatFocusFix52325=true;
 const $=id=>document.getElementById(id),screen=$('messages'),thread=$('chatThread'),bottom=document.querySelector('.bottom');
 if(!screen||!thread)return;let focusTimer=0;
 function updateViewport(){const vv=window.visualViewport,header=document.querySelector('#zyraApp .top');const top=header?Math.max(0,Math.round(header.getBoundingClientRect().bottom)):0;const keyboard=vv?Math.max(0,Math.round(window.innerHeight-(vv.height+vv.offsetTop))):0;document.documentElement.style.setProperty('--zyra-chat-top',top+'px');document.documentElement.style.setProperty('--zyra-keyboard-height',keyboard+'px')}
 function isThreadOpen(){return screen.classList.contains('active')&&thread.style.display!=='none'&&Number(window.activeChatId||0)>0}
 function setFocusMode(force){const open=typeof force==='boolean'?force:isThreadOpen();screen.classList.toggle('chat-open',open);document.body.classList.toggle('zyra-chat-active',open);if(bottom)bottom.classList.toggle('zyra-chat-hidden',open);updateViewport();if(open){const list=$('messageList');if(list)requestAnimationFrame(()=>{list.scrollTop=list.scrollHeight})}return open}
 function focusComposer(){clearTimeout(focusTimer);focusTimer=setTimeout(()=>{if(!isThreadOpen())return;const input=$('messageInput');if(input){input.disabled=false;input.readOnly=false;input.focus({preventScroll:true})}updateViewport()},180)}
 const openCore=window.openChat;if(typeof openCore==='function')window.openChat=async function(){const result=await openCore.apply(this,arguments);requestAnimationFrame(()=>{if(setFocusMode(true))focusComposer()});return result};
 const closeCore=window.closeChat;if(typeof closeCore==='function')window.closeChat=function(){clearTimeout(focusTimer);const result=closeCore.apply(this,arguments);setFocusMode(false);return result};
 const goCore=window.go;if(typeof goCore==='function')window.go=function(id){const result=goCore.apply(this,arguments);requestAnimationFrame(()=>{if(id!=='messages')setFocusMode(false);else if(isThreadOpen())setFocusMode(true)});return result};
 const observer=new MutationObserver(()=>{const open=isThreadOpen();if(open!==screen.classList.contains('chat-open'))setFocusMode(open)});observer.observe(thread,{attributes:true,attributeFilter:['style']});
 document.addEventListener('focusin',e=>{if(e.target&&e.target.id==='messageInput'&&isThreadOpen()){setFocusMode(true);setTimeout(updateViewport,80)}});
 document.addEventListener('focusout',e=>{if(e.target&&e.target.id==='messageInput')setTimeout(updateViewport,220)});
 window.addEventListener('resize',updateViewport,{passive:true});if(window.visualViewport){window.visualViewport.addEventListener('resize',updateViewport,{passive:true});window.visualViewport.addEventListener('scroll',updateViewport,{passive:true})}
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)updateViewport()});updateViewport();if(isThreadOpen()){setFocusMode(true);focusComposer()}
})();
</script>

"""

if "</body></html>" in HTML:
    HTML = HTML.replace("</body></html>", _ZYRA_EDITOR_CSS + _ZYRA_EDITOR_JS + _ZYRA_CHAT_FOCUS_FIX + "</body></html>", 1)
else:
    raise RuntimeError("Não foi encontrado o fecho do HTML para instalar o editor.")

# ZYRA V5.23.26 — separação dos painéis e métricas individuais.
HTML = HTML.replace(
    '<div class="card" id="zyraAdminEntry" style="display:none"><b>ZYRA · Painel profissional</b><p class="small">Indicadores da plataforma, denúncias e moderação.</p><button class="primary" onclick="openZYRAAdmin()">Abrir painel de administração</button><div id="zyraAdminPanel"></div></div>',
    """<div class="dashboard-entry card" id="zyraAdminEntry" style="display:none"><button class="dashboard-entry-button" type="button" onclick="go('stats')"><span class="dashboard-entry-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/></svg></span><span class="dashboard-entry-copy"><b>Painel de Administração</b><small>Acesso exclusivo ao proprietário · Gestão e moderação da ZYRA</small></span><span class="dashboard-entry-chevron">›</span></button></div><div class="dashboard-entry card" id="zyraProfessionalEntry"><button class="dashboard-entry-button" type="button" onclick="go('professional')"><span class="dashboard-entry-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-5 5"/><path d="M15 9h4v4"/></svg></span><span class="dashboard-entry-copy"><b>Painel Profissional</b><small>Estatísticas das tuas publicações, Loops e comunidade</small></span><span class="dashboard-entry-chevron">›</span></button></div>""",
    1
)
HTML = HTML.replace(
    '<section id="stats" class="screen"><h2 class="title">Painel de estatísticas</h2>',
    '<section id="professional" class="screen"><h2 class="title">Painel Profissional</h2><p class="small">Acompanha o desempenho do conteúdo da tua própria conta.</p><div class="card"><div id="zyraProfessionalStats" class="grid"><div class="empty">A carregar as tuas estatísticas…</div></div><button class="primary" type="button" onclick="openZYRAProfessional()">Atualizar estatísticas</button></div></section><section id="stats" class="screen"><h2 class="title">Painel de Administração</h2>',
    1
)
_ZYRA_DASHBOARD_UI = r"""
<style>
.dashboard-entry{padding:8px!important}.dashboard-entry-button{display:flex;align-items:center;gap:13px;width:100%;padding:12px 8px;border:0;background:transparent;color:inherit;text-align:left}
.dashboard-entry-icon{width:62px;height:62px;flex:0 0 62px;display:grid;place-items:center;border-radius:15px;background:linear-gradient(135deg,#8422ff,#df35c8);color:#fff;box-shadow:0 0 17px #a52cff44}
.dashboard-entry-icon svg{width:34px;height:34px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.dashboard-entry-copy{flex:1;min-width:0}.dashboard-entry-copy b{display:block;font-size:15px}.dashboard-entry-copy small{display:block;margin-top:4px;color:#bdaaca;font-size:11px;line-height:1.4}.dashboard-entry-chevron{font-size:25px;color:#c65bff}
.zyra-dashboard-stat{min-width:0;padding:13px 10px;border:1px solid #59316f;border-radius:15px;background:linear-gradient(145deg,#251535,#180e23)}
.zyra-dashboard-stat b{display:block;color:#d99aff;font-size:11px;line-height:1.3;overflow-wrap:anywhere}.zyra-dashboard-stat strong{display:block;margin-top:8px;font-size:25px;color:#fff}
body.zyra-light .dashboard-entry-copy small{color:#756381}body.zyra-light .zyra-dashboard-stat{background:#fff;border-color:#dfd1e8}body.zyra-light .zyra-dashboard-stat strong{color:#24152f}
</style>
<script>
async function openZYRAProfessional(){
 const box=$("zyraProfessionalStats");if(!box)return;box.innerHTML='<div class="empty">A carregar as tuas estatísticas…</div>';
 try{
  const r=await socialRequest("/api/social/professional/dashboard");
  const labels={publicacoes:"Publicações",fotografias:"Fotografias",loops:"Loops",amigos:"Amigos",reacoes_recebidas:"Reações recebidas",comentarios_recebidos:"Comentários recebidos",visualizacoes_loops:"Visualizações dos Loops"};
  box.innerHTML=Object.entries(r.stats||{}).map(([k,v])=>`<div class="zyra-dashboard-stat"><b>${esc(labels[k]||k)}</b><strong>${Number(v)||0}</strong></div>`).join("");
 }catch(e){box.innerHTML=`<div class="empty">${esc(e.message||"Não foi possível carregar as estatísticas.")}</div>`}
}
window.openZYRAAdmin=async function(){
 const box=$("zyraStatsPanel")||$("zyraAdminPanel"),entry=$("zyraAdminEntry"),tab=document.querySelector('[data-screen="stats"]');
 if(box)box.innerHTML="A verificar autorização de administração…";
 try{
  const r=await socialRequest("/api/social/admin/dashboard");if(entry)entry.style.display="block";if(tab)tab.style.display="";
  if(!box)return;
  box.innerHTML=`<div class="grid">${Object.entries(r.stats||{}).map(([k,v])=>`<div class="profile-info-chip"><b>${esc(k.replaceAll("_"," ").toUpperCase())}</b><span>${Number(v)}</span></div>`).join("")}</div><h3>Denúncias pendentes</h3>${(r.reports||[]).length?r.reports.map(x=>`<div class="rowline"><span style="flex:1"><b>${esc(x.reporter)}</b><small class="small" style="display:block">${esc(x.reason)} · Publicação: ${esc(x.body||"").slice(0,90)}</small></span><button onclick="reviewZYRAReport(${x.id},'reviewed')">Rever</button><button onclick="reviewZYRAReport(${x.id},'dismissed')">Arquivar</button></div>`).join(""):"<p class=small>Sem denúncias pendentes.</p>"}`;
 }catch(e){if(entry)entry.style.display="none";if(tab)tab.style.display="none";if(box)box.innerHTML=`<div class="admin-help"><b>Acesso reservado</b><p>${esc(e.message||"Esta conta não tem autorização de administração.")}</p></div>`}
};
const zyraGoDash526=window.go;
if(typeof zyraGoDash526==="function"){window.go=function(id,el){const result=zyraGoDash526.apply(this,arguments);if(id==="professional")openZYRAProfessional();if(id==="stats")openZYRAAdmin();return result}}
</script>
"""
HTML = HTML.replace("</body></html>", _ZYRA_DASHBOARD_UI + "</body></html>", 1)
HTML = re.sub(r"<title>.*?</title>", "<title>ZYRA — V5.23.26</title>", HTML, count=1, flags=re.I)


# ZYRA V5.23.27 — nome fora da capa e indicador único de presença no avatar.
# Usa o estado online já calculado pelo backend (janela de 90 segundos).
HTML = HTML.replace("</body></html>", r"""
<style id="zyra-profile-presence-v52327">
/* A capa fica livre; o avatar sobrepõe apenas a margem inferior e o nome fica abaixo. */
.zyra-profile-hero .profilecover{
  height:clamp(150px,38vw,205px)!important;
  min-height:150px!important;max-height:205px!important;
  margin:0!important;position:relative!important;overflow:hidden!important;
}
.zyra-profile-hero .profilehead{
  margin-top:0!important;padding:0 16px 12px!important;
  display:flex!important;align-items:flex-end!important;gap:13px!important;
  position:relative!important;z-index:2!important;
}
.zyra-profile-hero .profilehead .avatar{
  position:relative!important;margin-top:-48px!important;
  z-index:3!important;flex:0 0 104px!important;
  width:104px!important;height:104px!important;
}
.zyra-profile-nameblock{
  min-width:0!important;flex:1!important;padding:0 0 7px!important;
  align-self:flex-end!important;
}
.zyra-profile-nameblock h2{
  position:static!important;text-shadow:none!important;
  overflow-wrap:anywhere!important;
}
.zyra-profile-meta .zyra-public-presence,
.zyra-profile-meta #publicPresence{display:none!important}
.zyra-presence-indicator{
  position:absolute!important;right:2px!important;bottom:3px!important;
  width:19px!important;height:19px!important;border-radius:50%!important;
  border:3px solid #170d22!important;background:#85818b!important;
  box-shadow:0 1px 5px #0008!important;z-index:8!important;
}
.zyra-presence-indicator.is-online{background:#22c977!important;box-shadow:0 0 9px #22c97788!important}
body.zyra-light .zyra-presence-indicator{border-color:#fff!important}
@media(max-width:390px){
 .zyra-profile-hero .profilehead{gap:10px!important;padding-left:13px!important}
 .zyra-profile-hero .profilehead .avatar{width:94px!important;height:94px!important;flex-basis:94px!important;margin-top:-42px!important}
}
</style>
<script id="zyra-profile-presence-v52327">
(function(){
  const $=id=>document.getElementById(id);
  let viewedOnline=false;
  function setDot(avatarId,online){
    const avatar=$(avatarId);if(!avatar)return;
    let dot=avatar.querySelector('.zyra-presence-indicator');
    if(!dot){dot=document.createElement('i');dot.className='zyra-presence-indicator';dot.setAttribute('aria-label','Estado de presença');avatar.appendChild(dot)}
    dot.classList.toggle('is-online',!!online);
    dot.title=online?'Online':'Offline';
  }
  function syncDots(){
    const own=!!window.currentUser;
    if($('profile')?.classList.contains('active'))setDot('profileAvatar',own);
    if($('publicProfile')?.classList.contains('active'))setDot('publicAvatar',viewedOnline);
  }
  const request=window.socialRequest;
  if(typeof request==='function'&&!request.__zyraPresenceWrapped){
    const wrapped=async function(url){
      const result=await request.apply(this,arguments);
      if(typeof url==='string'&&url.startsWith('/api/social/profile?')&&result?.profile){
        viewedOnline=!!result.profile.online;
        setTimeout(syncDots,0);
      }
      return result;
    };
    wrapped.__zyraPresenceWrapped=true;
    window.socialRequest=wrapped;
  }
  const oldView=window.viewUserProfile;
  if(typeof oldView==='function'&&!oldView.__zyraPresenceWrapped){
    const wrapped=async function(){
      const result=await oldView.apply(this,arguments);
      setTimeout(syncDots,0);setTimeout(syncDots,300);
      return result;
    };
    wrapped.__zyraPresenceWrapped=true;
    window.viewUserProfile=wrapped;
  }
  const oldGo=window.go;
  if(typeof oldGo==='function'&&!oldGo.__zyraPresenceWrapped){
    const wrapped=function(){
      const result=oldGo.apply(this,arguments);
      setTimeout(syncDots,0);setTimeout(syncDots,200);
      return result;
    };
    wrapped.__zyraPresenceWrapped=true;
    window.go=wrapped;
  }
  document.addEventListener('DOMContentLoaded',()=>{
    syncDots();
    const observer=new MutationObserver(syncDots);
    ['profile','publicProfile'].forEach(id=>{const el=$(id);if(el)observer.observe(el,{attributes:true,attributeFilter:['class']})});
  });
  setInterval(()=>{
    if($('publicProfile')?.classList.contains('active')){
      const id=Number(window.zyraViewedProfileId||0);
      if(id>0&&typeof window.socialRequest==='function'){
        window.socialRequest('/api/social/presence?user_id='+id).then(r=>{
          viewedOnline=!!r.online;syncDots();
          const text=$('publicPresence');if(text)text.textContent=viewedOnline?'Online':'Offline';
        }).catch(()=>{});
      }
    }
    syncDots();
  },30000);
  setTimeout(syncDots,500);
})();
</script>
</body></html>""", 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.27</title>', HTML, count=1)




# ============================================================
# ZYRA V5.23.28 — Centro de controlo, preferências e administração
# Extensão incremental sobre V5.23.27. Não apaga dados existentes.
# ============================================================
_ZYRA_V528_ORIG_INIT_DB = init_db

def init_db():
    _ZYRA_V528_ORIG_INIT_DB()
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS zyra_user_preferences(
          user_id INTEGER PRIMARY KEY, preferences_json TEXT NOT NULL DEFAULT '{}', updated_at REAL NOT NULL,
          FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_admin_user_status(
          user_id INTEGER PRIMARY KEY, status TEXT NOT NULL DEFAULT 'active', reason TEXT NOT NULL DEFAULT '',
          updated_by INTEGER, updated_at REAL NOT NULL,
          FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_admin_audit(
          id INTEGER PRIMARY KEY AUTOINCREMENT, admin_id INTEGER NOT NULL, action TEXT NOT NULL,
          target_user_id INTEGER, details TEXT NOT NULL DEFAULT '', created_at REAL NOT NULL,
          FOREIGN KEY(admin_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        """)


def _zyra_admin_allowed(user):
    allow={x.strip().lower() for x in os.environ.get('ZYRA_ADMIN_EMAILS','').split(',') if x.strip()}
    # Pydroid 3: permite configurar o proprietário num pequeno ficheiro local,
    # sem colocar o e-mail diretamente no código-fonte.
    config_path=Path(os.environ.get('ZYRA_ADMIN_CONFIG', str(BASE_DIR / 'ZYRA_ADMIN_CONFIG.json')))
    try:
        if config_path.is_file():
            cfg=json.loads(config_path.read_text(encoding='utf-8'))
            emails=cfg.get('admin_emails', []) if isinstance(cfg,dict) else []
            if isinstance(emails,str): emails=[emails]
            allow.update(str(x).strip().lower() for x in emails if str(x).strip())
    except (OSError,ValueError,TypeError):
        pass
    return bool(user and (user.get('email') or '').strip().lower() in allow)

_ZYRA_V528_ORIG_GET_USER = get_user_for_token
def get_user_for_token(token):
    user=_ZYRA_V528_ORIG_GET_USER(token)
    if not user: return None
    try:
        with connect_db() as db:
            row=db.execute('SELECT status FROM zyra_admin_user_status WHERE user_id=?',(user['id'],)).fetchone()
        if row and row['status'] in ('suspended','disabled'):
            return None
    except sqlite3.OperationalError:
        pass
    return user

_ZYRA_V528_ORIG_GET = ZYRAHandler.do_GET

def _zyra_v528_send_settings(self,user):
    with connect_db() as db:
        row=db.execute('SELECT preferences_json FROM zyra_user_preferences WHERE user_id=?',(user['id'],)).fetchone()
    defaults={'profile_visibility':'public','message_privacy':'friends','friend_requests':True,'show_online':True,'notifications':True,'email_notifications':False,'data_saver':True,'autoplay':False,'theme':'dark','language':'pt','tag_review':True}
    if row:
        try: defaults.update(json.loads(row['preferences_json']))
        except Exception: pass
    self.send_json(200,{'preferences':defaults})

def do_GET(self):
    user=self.current_user()
    if self.path == '/api/social/settings':
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        return _zyra_v528_send_settings(self,user)
    if self.path == '/api/social/blocked':
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        with connect_db() as db:
            rows=db.execute('SELECT u.id,u.name FROM social_blocks b JOIN auth_users u ON u.id=b.blocked_id WHERE b.blocker_id=? ORDER BY b.created_at DESC',(user['id'],)).fetchall()
        self.send_json(200,{'users':[dict(x) for x in rows]}); return
    if self.path.startswith('/api/social/admin/users'):
        if not _zyra_admin_allowed(user): self.send_json(403,{'error':'Acesso exclusivo ao administrador.'}); return
        from urllib.parse import urlparse,parse_qs
        q=parse_qs(urlparse(self.path).query)
        term=(q.get('q',[''])[0] or '').strip()[:80]
        with connect_db() as db:
            rows=db.execute("""SELECT u.id,u.name,u.email,u.created_at,
              COALESCE(s.status,'active') status,
              (SELECT COUNT(*) FROM social_posts p WHERE p.user_id=u.id) posts,
              (SELECT COUNT(*) FROM friendships f WHERE f.user_low=u.id OR f.user_high=u.id) friends
              FROM auth_users u LEFT JOIN zyra_admin_user_status s ON s.user_id=u.id
              WHERE (?='' OR u.name LIKE ? OR u.email LIKE ?)
              ORDER BY u.created_at DESC LIMIT 100""",(term,'%'+term+'%','%'+term+'%')).fetchall()
        self.send_json(200,{'users':[dict(x) for x in rows]}); return
    if self.path == '/api/social/admin/audit':
        if not _zyra_admin_allowed(user): self.send_json(403,{'error':'Acesso exclusivo ao administrador.'}); return
        with connect_db() as db:
            rows=db.execute('SELECT a.action,a.target_user_id,a.details,a.created_at,u.name admin_name FROM zyra_admin_audit a JOIN auth_users u ON u.id=a.admin_id ORDER BY a.id DESC LIMIT 100').fetchall()
        self.send_json(200,{'actions':[dict(x) for x in rows]}); return
    return _ZYRA_V528_ORIG_GET(self)
ZYRAHandler.do_GET=do_GET

_ZYRA_V528_ORIG_POST = ZYRAHandler.do_POST

def do_POST(self):
    if self.path.startswith('/api/social/') and self.path in ('/api/social/settings','/api/social/password','/api/social/unblock','/api/social/admin/user-action','/api/social/admin/delete-post'):
        user=self.current_user()
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)}); return
        if self.path == '/api/social/unblock':
            target=int(payload.get('user_id',0))
            with connect_db() as db: db.execute('DELETE FROM social_blocks WHERE blocker_id=? AND blocked_id=?',(user['id'],target))
            self.send_json(200,{'ok':True}); return
        if self.path == '/api/social/settings':
            allowed={'profile_visibility':('public','friends','private'),'message_privacy':('everyone','friends','nobody'),'theme':('dark','light'),'language':('pt','en','fr','es')}
            defaults={'profile_visibility':'public','message_privacy':'friends','friend_requests':True,'show_online':True,'notifications':True,'email_notifications':False,'data_saver':True,'autoplay':False,'theme':'dark','language':'pt','tag_review':True}
            with connect_db() as db:
                row=db.execute('SELECT preferences_json FROM zyra_user_preferences WHERE user_id=?',(user['id'],)).fetchone()
                if row:
                    try: defaults.update(json.loads(row['preferences_json']))
                    except Exception: pass
                incoming=payload.get('preferences',{})
                if not isinstance(incoming,dict): self.send_json(400,{'error':'Preferências inválidas.'}); return
                for k,v in incoming.items():
                    if k in allowed:
                        if v not in allowed[k]: self.send_json(400,{'error':'Valor inválido para '+k}); return
                        defaults[k]=v
                    elif k in ('friend_requests','show_online','notifications','email_notifications','data_saver','autoplay','tag_review'):
                        if not isinstance(v,bool): self.send_json(400,{'error':'A opção '+k+' deve ser verdadeira ou falsa.'}); return
                        defaults[k]=v
                db.execute('INSERT INTO zyra_user_preferences(user_id,preferences_json,updated_at) VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET preferences_json=excluded.preferences_json,updated_at=excluded.updated_at',(user['id'],json.dumps(defaults,ensure_ascii=False),time.time()))
            self.send_json(200,{'ok':True,'preferences':defaults}); return
        if self.path == '/api/social/password':
            old=str(payload.get('current_password','')); new=str(payload.get('new_password',''))
            if len(new)<8 or len(new)>128: self.send_json(400,{'error':'A nova palavra-passe deve ter entre 8 e 128 caracteres.'}); return
            with connect_db() as db:
                row=db.execute('SELECT password_hash,password_salt FROM auth_users WHERE id=?',(user['id'],)).fetchone()
                if not row or not verify_password(old,row['password_salt'],row['password_hash']): self.send_json(403,{'error':'A palavra-passe atual está incorreta.'}); return
                salt,digest=password_record(new)
                db.execute('UPDATE auth_users SET password_hash=?,password_salt=? WHERE id=?',(digest,salt,user['id']))
                db.execute('DELETE FROM auth_sessions WHERE user_id=?',(user['id'],))
            self.send_json(200,{'ok':True,'message':'Palavra-passe alterada. Inicia sessão novamente.'},clear_cookie=True); return
        if not _zyra_admin_allowed(user): self.send_json(403,{'error':'Acesso exclusivo ao administrador.'}); return
        if self.path == '/api/social/admin/delete-post':
            pid=int(payload.get('post_id',0))
            with connect_db() as db:
                cur=db.execute('DELETE FROM social_posts WHERE id=?',(pid,))
                if not cur.rowcount: self.send_json(404,{'error':'Publicação não encontrada.'}); return
                db.execute('INSERT INTO zyra_admin_audit(admin_id,action,target_user_id,details,created_at) VALUES(?,?,?,?,?)',(user['id'],'delete_post',None,'Publicação #'+str(pid),time.time()))
            self.send_json(200,{'ok':True}); return
        if self.path == '/api/social/admin/user-action':
            target=int(payload.get('user_id',0)); action=str(payload.get('action','')); reason=str(payload.get('reason',''))[:300]
            if target==user['id'] and action in ('suspend','disable','delete'): self.send_json(400,{'error':'Não podes suspender, desativar ou eliminar a tua própria conta administradora.'}); return
            with connect_db() as db:
                exists=db.execute('SELECT id FROM auth_users WHERE id=?',(target,)).fetchone()
                if not exists: self.send_json(404,{'error':'Utilizador não encontrado.'}); return
                if action=='activate':
                    db.execute('DELETE FROM zyra_admin_user_status WHERE user_id=?',(target,))
                elif action in ('suspend','disable'):
                    status='suspended' if action=='suspend' else 'disabled'
                    db.execute('INSERT INTO zyra_admin_user_status(user_id,status,reason,updated_by,updated_at) VALUES(?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET status=excluded.status,reason=excluded.reason,updated_by=excluded.updated_by,updated_at=excluded.updated_at',(target,status,reason,user['id'],time.time()))
                    db.execute('DELETE FROM auth_sessions WHERE user_id=?',(target,))
                elif action=='delete':
                    db.execute('DELETE FROM auth_users WHERE id=?',(target,))
                else: self.send_json(400,{'error':'Ação administrativa inválida.'}); return
                db.execute('INSERT INTO zyra_admin_audit(admin_id,action,target_user_id,details,created_at) VALUES(?,?,?,?,?)',(user['id'],action,target,reason,time.time()))
            self.send_json(200,{'ok':True}); return
    return _ZYRA_V528_ORIG_POST(self)
ZYRAHandler.do_POST=do_POST

# Interface das definições, gestão de utilizadores e ferramentas de segurança.
_ZYRA_V528_SETTINGS = r"""
<div class="card zyra-settings-v528">
 <h3>Privacidade e visibilidade</h3>
 <label class="zyra-setting">Quem pode ver o teu perfil <select id="zPrefProfile" class="field"><option value="public">Todos</option><option value="friends">Amigos</option><option value="private">Só eu</option></select></label>
 <label class="zyra-setting">Quem pode enviar mensagens <select id="zPrefMessages" class="field"><option value="everyone">Todos</option><option value="friends">Amigos</option><option value="nobody">Ninguém</option></select></label>
 <label class="zyra-setting"><span>Aceitar pedidos de amizade</span><input id="zPrefFriends" type="checkbox" class="toggle"></label>
 <label class="zyra-setting"><span>Mostrar quando estou online</span><input id="zPrefOnline" type="checkbox" class="toggle"></label>
 <label class="zyra-setting"><span>Rever identificações antes de aparecerem</span><input id="zPrefTagReview" type="checkbox" class="toggle"></label>
 <h3>Notificações</h3>
 <label class="zyra-setting"><span>Notificações na ZYRA</span><input id="zPrefNotifications" type="checkbox" class="toggle"></label>
 <label class="zyra-setting"><span>Avisos por e-mail (preparado para integração)</span><input id="zPrefEmail" type="checkbox" class="toggle"></label>
 <h3>Dados móveis e aparência</h3>
 <label class="zyra-setting"><span>Poupança de dados móveis</span><input id="zPrefSaver" type="checkbox" class="toggle"></label>
 <label class="zyra-setting"><span>Reprodução automática de vídeos</span><input id="zPrefAutoplay" type="checkbox" class="toggle"></label>
 <label class="zyra-setting">Aparência <select id="zPrefTheme" class="field"><option value="dark">Modo escuro</option><option value="light">Modo claro</option></select></label>
 <label class="zyra-setting">Idioma <select id="zPrefLanguage" class="field"><option value="pt">Português</option><option value="en">English</option><option value="fr">Français</option><option value="es">Español</option></select></label>
 <button class="primary" onclick="saveZYRASettings528()">Guardar definições</button>
</div>
<div class="card"><h3>Segurança da conta</h3><input id="zCurrentPass" class="field" type="password" autocomplete="current-password" placeholder="Palavra-passe atual"><input id="zNewPass" class="field" type="password" autocomplete="new-password" placeholder="Nova palavra-passe (mínimo 8 caracteres)"><button class="primary" onclick="changeZYRAPassword528()">Alterar palavra-passe</button><p class="small">A alteração encerra as sessões existentes por segurança.</p></div>
<div class="card"><h3>Os teus dados</h3><button class="account-tool" onclick="exportZYRAData528()"><b>Descarregar os meus dados</b><small>Exporta o estado da tua conta em JSON</small></button><button class="account-tool" onclick="loadZYRABlocked528()"><b>Ver utilizadores bloqueados</b><small>Consulta a tua lista de bloqueios</small></button><div id="zBlockedList" class="small"></div></div>
"""
# Insert settings extension inside the existing settings screen.
idx=HTML.find('<section id="settings"')
if idx>=0:
    end=HTML.find('</section>',idx)
    if end>=0: HTML=HTML[:end]+_ZYRA_V528_SETTINGS+HTML[end:]
# Add admin users area to admin dashboard screen.
admin_users_html=r"""<div class="card" id="zyraAdminUsers528"><h3>Gestão de utilizadores</h3><input id="zyraAdminSearch528" class="field" placeholder="Pesquisar nome ou e-mail" oninput="searchZYRAAdminUsers528()"><div id="zyraAdminUsersList528" class="small">Carrega para consultar utilizadores.</div><button class="actions" onclick="loadZYRAAdminUsers528()">Atualizar utilizadores</button></div><div class="card"><h3>Registo de ações administrativas</h3><div id="zyraAdminAudit528" class="small"></div><button onclick="loadZYRAAdminAudit528()">Atualizar registo</button></div>"""
idx=HTML.find('<section id="stats"')
if idx>=0:
    end=HTML.find('</section>',idx)
    if end>=0: HTML=HTML[:end]+admin_users_html+HTML[end:]

_ZYRA_V528_JS = r"""
<style>
.zyra-settings-v528 h3{margin:18px 0 8px;color:#e5b5ff}.zyra-setting{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 4px;border-bottom:1px solid #49305a;font-size:14px}.zyra-setting select{max-width:55%;margin:0}.zyra-setting .toggle{width:22px;height:22px;flex:0 0 auto}.zyra-admin-user{padding:12px 4px;border-bottom:1px solid #49305a}.zyra-admin-user small{display:block;color:#bdaaca;overflow-wrap:anywhere}.zyra-admin-actions{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.zyra-admin-actions button{border:1px solid #70418b;border-radius:10px;background:#2a1838;padding:8px;font-size:12px}.zyra-admin-actions .danger{background:#541c36}.zyra-admin-user .status{font-size:11px;color:#dcaaff}
body.zyra-light .zyra-setting{border-color:#e3d4eb;color:#24152f}body.zyra-light .zyra-admin-user{border-color:#e3d4eb}
</style>
<script>
async function loadZYRASettings528(){try{const r=await socialRequest('/api/social/settings');const p=r.preferences||{};const map={zPrefProfile:'profile_visibility',zPrefMessages:'message_privacy',zPrefFriends:'friend_requests',zPrefOnline:'show_online',zPrefTagReview:'tag_review',zPrefNotifications:'notifications',zPrefEmail:'email_notifications',zPrefSaver:'data_saver',zPrefAutoplay:'autoplay',zPrefTheme:'theme',zPrefLanguage:'language'};for(const [id,key] of Object.entries(map)){const el=$(id);if(!el)continue;if(el.type==='checkbox')el.checked=!!p[key];else el.value=p[key]||el.value;} }
catch(e){toast(e.message||'Não foi possível carregar as definições.')}}
async function saveZYRASettings528(){const p={profile_visibility:$('zPrefProfile').value,message_privacy:$('zPrefMessages').value,friend_requests:$('zPrefFriends').checked,show_online:$('zPrefOnline').checked,tag_review:$('zPrefTagReview').checked,notifications:$('zPrefNotifications').checked,email_notifications:$('zPrefEmail').checked,data_saver:$('zPrefSaver').checked,autoplay:$('zPrefAutoplay').checked,theme:$('zPrefTheme').value,language:$('zPrefLanguage').value};try{const r=await socialRequest('/api/social/settings','POST',{preferences:p});document.body.classList.toggle('zyra-light',p.theme==='light');if(typeof data==='object'&&data.preferences)data.preferences={...(data.preferences||{}),...p};toast('Definições guardadas na tua conta.');}catch(e){toast(e.message||'Erro ao guardar.')}}
async function changeZYRAPassword528(){const current=$('zCurrentPass').value,newp=$('zNewPass').value;if(!current||!newp){toast('Preenche as duas palavras-passe.');return}try{const r=await socialRequest('/api/social/password','POST',{current_password:current,new_password:newp});toast(r.message||'Palavra-passe alterada.');setTimeout(()=>location.reload(),1200)}catch(e){toast(e.message||'Não foi possível alterar a palavra-passe.')}}
function exportZYRAData528(){const blob=new Blob([JSON.stringify({account:currentUser,profile:data,exported_at:new Date().toISOString()},null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='zyra-meus-dados.json';a.click();URL.revokeObjectURL(a.href)}
async function unblockZYRAUser528(id){try{await socialRequest('/api/social/unblock','POST',{user_id:id});loadZYRABlocked528();toast('Utilizador desbloqueado.')}catch(e){toast(e.message)}}
async function loadZYRABlocked528(){const box=$('zBlockedList');if(box)box.textContent='A consultar bloqueios…';try{const r=await socialRequest('/api/social/blocked');if(box)box.innerHTML=(r.users||[]).map(x=>`<div class="rowline"><span>${esc(x.name)}</span><button onclick="unblockZYRAUser528(${Number(x.id)})">Desbloquear</button></div>`).join('')||'Não tens utilizadores bloqueados.'}catch(e){if(box)box.textContent='A lista de bloqueios ainda não está disponível nesta versão do servidor.'}}
async function loadZYRAAdminUsers528(term=''){const box=$('zyraAdminUsersList528');if(!box)return;box.textContent='A carregar…';try{const r=await socialRequest('/api/social/admin/users?q='+encodeURIComponent(term));box.innerHTML=(r.users||[]).map(u=>`<div class="zyra-admin-user"><b>${esc(u.name)}</b><small>${esc(u.email)} · #${Number(u.id)} · ${Number(u.posts)} publicações · ${Number(u.friends)} amigos</small><span class="status">Estado: ${esc(u.status)}</span><div class="zyra-admin-actions">${u.status==='active'?`<button onclick="adminUserAction528(${u.id},'suspend')">Suspender</button><button onclick="adminUserAction528(${u.id},'disable')">Desativar</button>`:`<button onclick="adminUserAction528(${u.id},'activate')">Reativar</button>`}<button class="danger" onclick="adminUserAction528(${u.id},'delete')">Eliminar conta</button></div></div>`).join('')||'Nenhum utilizador encontrado.'}catch(e){box.textContent=e.message||'Falha ao carregar utilizadores.'}}
let zyraAdminSearchTimer528;function searchZYRAAdminUsers528(){clearTimeout(zyraAdminSearchTimer528);zyraAdminSearchTimer528=setTimeout(()=>loadZYRAAdminUsers528($('zyraAdminSearch528')?.value||''),300)}
async function adminUserAction528(id,action){const labels={suspend:'suspender',disable:'desativar',activate:'reativar',delete:'eliminar'};if(!confirm('Confirmas '+labels[action]+' esta conta?'))return;let reason='Ação administrativa ZYRA';if(action==='suspend'||action==='disable'){reason=prompt('Motivo da ação (opcional):')||reason}try{await socialRequest('/api/social/admin/user-action','POST',{user_id:id,action,reason});toast('Ação administrativa concluída.');loadZYRAAdminUsers528($('zyraAdminSearch528')?.value||'');loadZYRAAdminAudit528()}catch(e){toast(e.message||'Ação não concluída.')}}
async function loadZYRAAdminAudit528(){const box=$('zyraAdminAudit528');if(!box)return;try{const r=await socialRequest('/api/social/admin/audit');box.innerHTML=(r.actions||[]).map(a=>`<div class="rowline"><span><b>${esc(a.action)}</b><small class="small">${esc(a.admin_name)} · utilizador #${Number(a.target_user_id||0)} · ${esc(a.details)}</small></span></div>`).join('')||'Sem ações registadas.'}catch(e){box.textContent=e.message}}
const zyraOpenAdmin528=window.openZYRAAdmin;window.openZYRAAdmin=async function(){if(typeof zyraOpenAdmin528==='function')await zyraOpenAdmin528();await loadZYRAAdminUsers528();await loadZYRAAdminAudit528()};
const zyraGoSettings528=window.go;if(typeof zyraGoSettings528==='function')window.go=function(id,el){const r=zyraGoSettings528.apply(this,arguments);if(id==='settings')loadZYRASettings528();if(id==='stats'){loadZYRAAdminUsers528();loadZYRAAdminAudit528()}return r};
document.addEventListener('DOMContentLoaded',()=>{if($('settings')?.classList.contains('active'))loadZYRASettings528()});
</script>
"""
HTML=HTML.replace('</body></html>',_ZYRA_V528_JS+'</body></html>',1)
HTML=re.sub(r'<title>ZYRA — [^<]+</title>','<title>ZYRA — V5.23.28</title>',HTML,count=1)


# ZYRA V5.23.29 — painéis visíveis no menu e configuração de proprietário no Pydroid.
_ZYRA_V529_UI = r"""
<style>
.zyra-dashboard-hub{padding:12px!important;margin:8px 0 16px!important;border:1px solid #65318a!important;background:linear-gradient(145deg,#241333,#160c20)!important}
.zyra-hub-heading{padding:5px 8px 9px;border-bottom:1px solid #503061;margin-bottom:4px}.zyra-hub-heading b{display:block;font-size:17px}.zyra-hub-heading small{display:block;color:#bdaaca;font-size:11px;margin-top:3px}
.zyra-dashboard-hub .dashboard-entry-button{border-bottom:1px solid #49305a}.zyra-dashboard-hub .dashboard-entry-button:last-child{border-bottom:0}
.zyra-dashboard-hub .dashboard-entry-icon{font-size:23px}
</style>
<script>
/* V5.23.29: os painéis passam a estar no menu principal, sem misturar permissões. */
(function(){
 const oldGo=window.go;
 if(typeof oldGo==='function')window.go=function(id,el){const r=oldGo.apply(this,arguments);if(id==='professional')setTimeout(()=>window.openZYRAProfessional?.(),0);if(id==='stats')setTimeout(()=>window.openZYRAAdmin?.(),0);return r};
 const oldAdmin=window.openZYRAAdmin;
 if(typeof oldAdmin==='function')window.openZYRAAdmin=async function(){
   await oldAdmin.apply(this,arguments);
   try{await socialRequest('/api/social/admin/dashboard');const hub=document.getElementById('zyraAdminHubEntry');if(hub)hub.style.display='flex';}
   catch(e){const hub=document.getElementById('zyraAdminHubEntry');if(hub)hub.style.display='none';}
 };
 async function checkAdminShortcut(){
   const hub=document.getElementById('zyraAdminHubEntry');if(!hub)return;
   try{await socialRequest('/api/social/admin/dashboard');hub.style.display='flex';}
   catch(e){hub.style.display='none';}
 }
 document.addEventListener('DOMContentLoaded',()=>{checkAdminShortcut();if(document.getElementById('settings')?.classList.contains('active'))window.loadZYRASettings528?.()});
 window.addEventListener('zyra:login',checkAdminShortcut);
})();
</script>
"""
_menu_needle='<section id="menu" class="screen"><h2 class="title">ZYRA</h2>'
_menu_insert=_menu_needle+"""
<div class="card zyra-dashboard-hub" id="zyraDashboardHub"><div class="zyra-hub-heading"><b>Centro de painéis</b><small>Ferramentas da tua conta e da plataforma</small></div><button class="dashboard-entry-button" type="button" onclick="go('professional')"><span class="dashboard-entry-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-5 5"/><path d="M15 9h4v4"/></svg></span><span class="dashboard-entry-copy"><b>Painel Profissional</b><small>Estatísticas das tuas publicações, fotografias, Loops e comunidade</small></span><span class="dashboard-entry-chevron">›</span></button><button class="dashboard-entry-button" id="zyraAdminHubEntry" type="button" style="display:none" onclick="go('stats')"><span class="dashboard-entry-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/></svg></span><span class="dashboard-entry-copy"><b>Painel de Administração</b><small>Acesso exclusivo ao proprietário · Gestão e segurança da ZYRA</small></span><span class="dashboard-entry-chevron">›</span></button></div>"""
if _menu_needle not in HTML: raise RuntimeError('Menu principal não encontrado para inserir os painéis.')
HTML=HTML.replace(_menu_needle,_menu_insert,1)
HTML = HTML.replace("</body></html>", _ZYRA_V529_UI + "</body></html>", 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.29</title>', HTML, count=1)












# ============================================================
# ZYRA V5.23.30 — Loops comunitários, seguir perfis/páginas,
# indicadores de novos Loops e criação/gestão básica de Páginas.
# Migração aditiva: preserva as tabelas e os dados anteriores.
# ============================================================
_ZYRA_V530_INIT = init_db
def init_db():
    _ZYRA_V530_INIT()
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS social_follows(
          follower_id INTEGER NOT NULL, target_user_id INTEGER NOT NULL, created_at REAL NOT NULL,
          PRIMARY KEY(follower_id,target_user_id),
          FOREIGN KEY(follower_id) REFERENCES auth_users(id) ON DELETE CASCADE,
          FOREIGN KEY(target_user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_social_follows_target ON social_follows(target_user_id,follower_id);
        CREATE TABLE IF NOT EXISTS social_loop_seen(
          user_id INTEGER NOT NULL, loop_id INTEGER NOT NULL, seen_at REAL NOT NULL,
          PRIMARY KEY(user_id,loop_id),
          FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE,
          FOREIGN KEY(loop_id) REFERENCES social_loops(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_pages(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, category TEXT NOT NULL,
          description TEXT NOT NULL DEFAULT '', avatar TEXT NOT NULL DEFAULT '', cover TEXT NOT NULL DEFAULT '',
          owner_id INTEGER NOT NULL, privacy TEXT NOT NULL DEFAULT 'public', created_at REAL NOT NULL,
          FOREIGN KEY(owner_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_page_members(
          page_id INTEGER NOT NULL, user_id INTEGER NOT NULL, role TEXT NOT NULL DEFAULT 'admin', joined_at REAL NOT NULL,
          PRIMARY KEY(page_id,user_id), FOREIGN KEY(page_id) REFERENCES zyra_pages(id) ON DELETE CASCADE,
          FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_page_follows(
          page_id INTEGER NOT NULL, user_id INTEGER NOT NULL, created_at REAL NOT NULL,
          PRIMARY KEY(page_id,user_id), FOREIGN KEY(page_id) REFERENCES zyra_pages(id) ON DELETE CASCADE,
          FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_page_loops(
          id INTEGER PRIMARY KEY AUTOINCREMENT, page_id INTEGER NOT NULL, caption TEXT NOT NULL DEFAULT '',
          video_data TEXT NOT NULL, mime_type TEXT NOT NULL, created_at REAL NOT NULL,
          FOREIGN KEY(page_id) REFERENCES zyra_pages(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_page_loop_seen(
          user_id INTEGER NOT NULL, loop_id INTEGER NOT NULL, seen_at REAL NOT NULL,
          PRIMARY KEY(user_id,loop_id), FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE,
          FOREIGN KEY(loop_id) REFERENCES zyra_page_loops(id) ON DELETE CASCADE
        );
        """)

_ZYRA_V530_GET = ZYRAHandler.do_GET
def _zyra_v530_get(self):
    from urllib.parse import urlparse, parse_qs
    parsed=urlparse(self.path); route=parsed.path; q=parse_qs(parsed.query)
    user=self.current_user()
    if route.startswith('/api/social/') and route in ('/api/social/loops/feed','/api/social/follows','/api/social/pages'):
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        with connect_db() as db:
            if route == '/api/social/loops/feed':
                rows=db.execute("""SELECT l.id,l.user_id,l.caption,l.video_data,l.mime_type,l.created_at,u.name,
                  (SELECT state_json FROM user_states s WHERE s.user_id=u.id) profile_state,
                  0 AS page_id,'' AS page_name,
                  EXISTS(SELECT 1 FROM social_loop_seen v WHERE v.user_id=? AND v.loop_id=l.id) seen
                  FROM social_loops l JOIN auth_users u ON u.id=l.user_id
                  WHERE l.user_id=? OR (l.user_id IN (SELECT target_user_id FROM social_follows WHERE follower_id=?) AND (l.audience='public' OR (l.audience='friends' AND EXISTS(SELECT 1 FROM friendships f WHERE (f.user_low=? AND f.user_high=l.user_id) OR (f.user_high=? AND f.user_low=l.user_id)))))
                  ORDER BY l.created_at DESC LIMIT 40""",(user['id'],user['id'],user['id'],user['id'],user['id'])).fetchall()
                result=[]
                for row in rows:
                    item=dict(row)
                    try: item['avatar']=json.loads(item.pop('profile_state') or '{}').get('avatar','')
                    except Exception: item['avatar']=''
                    item['time']=time.strftime('%d/%m/%Y %H:%M',time.localtime(item['created_at']))
                    item['new_loop']=not bool(item['seen'])
                    result.append(item)
                page_rows=db.execute("""SELECT l.id,l.page_id,l.caption,l.video_data,l.mime_type,l.created_at,p.name,
                  p.avatar, p.owner_id, EXISTS(SELECT 1 FROM zyra_page_loop_seen v WHERE v.user_id=? AND v.loop_id=l.id) seen
                  FROM zyra_page_loops l JOIN zyra_pages p ON p.id=l.page_id
                  WHERE l.page_id IN (SELECT page_id FROM zyra_page_follows WHERE user_id=?) OR p.owner_id=?
                  ORDER BY l.created_at DESC LIMIT 40""",(user['id'],user['id'],user['id'])).fetchall()
                for row in page_rows:
                    item=dict(row); item['user_id']=None; item['page_name']=item.pop('name'); item['name']=item['page_name']; item['new_loop']=not bool(item['seen']); item['time']=time.strftime('%d/%m/%Y %H:%M',time.localtime(item['created_at'])); result.append(item)
                result.sort(key=lambda x:x['created_at'],reverse=True)
                # Indicador por perfil/página seguida: verde somente se houver Loop ainda não visto.
                indicators=[]
                for r in db.execute("""SELECT u.id,u.name,(SELECT state_json FROM user_states s WHERE s.user_id=u.id) profile_state,
                    EXISTS(SELECT 1 FROM social_loops l WHERE l.user_id=u.id AND NOT EXISTS(SELECT 1 FROM social_loop_seen v WHERE v.user_id=? AND v.loop_id=l.id)) has_new
                    FROM social_follows f JOIN auth_users u ON u.id=f.target_user_id WHERE f.follower_id=?""",(user['id'],user['id'])).fetchall():
                    try: av=json.loads(r['profile_state'] or '{}').get('avatar','')
                    except Exception: av=''
                    indicators.append({'kind':'user','id':r['id'],'name':r['name'],'avatar':av,'has_new':bool(r['has_new'])})
                for r in db.execute("""SELECT p.id,p.name,p.avatar,EXISTS(SELECT 1 FROM zyra_page_loops l WHERE l.page_id=p.id AND NOT EXISTS(SELECT 1 FROM zyra_page_loop_seen v WHERE v.user_id=? AND v.loop_id=l.id)) has_new
                    FROM zyra_page_follows f JOIN zyra_pages p ON p.id=f.page_id WHERE f.user_id=?""",(user['id'],user['id'])).fetchall():
                    indicators.append({'kind':'page','id':r['id'],'name':r['name'],'avatar':r['avatar'],'has_new':bool(r['has_new'])})
                for item in result:
                    lk='page' if item.get('page_id') else 'user'; lid=item['id']
                    item['reaction_count']=db.execute('SELECT COUNT(*) FROM zyra_loop_reactions WHERE loop_kind=? AND loop_id=?',(lk,lid)).fetchone()[0]
                    item['comment_count']=db.execute('SELECT COUNT(*) FROM zyra_loop_comments WHERE loop_kind=? AND loop_id=?',(lk,lid)).fetchone()[0]
                    rr=db.execute('SELECT reaction FROM zyra_loop_reactions WHERE user_id=? AND loop_kind=? AND loop_id=?',(user['id'],lk,lid)).fetchone()
                    item['my_reaction']=rr['reaction'] if rr else ''
                self.send_json(200,{'loops':result,'indicators':indicators}); return
            if route == '/api/social/follows':
                target=int(q.get('user_id',['0'])[0])
                followed=bool(db.execute('SELECT 1 FROM social_follows WHERE follower_id=? AND target_user_id=?',(user['id'],target)).fetchone())
                self.send_json(200,{'following':followed}); return
            if route == '/api/social/pages':
                rows=db.execute("""SELECT p.*,(SELECT COUNT(*) FROM zyra_page_follows f WHERE f.page_id=p.id) followers,
                    EXISTS(SELECT 1 FROM zyra_page_follows f WHERE f.page_id=p.id AND f.user_id=?) following,
                    EXISTS(SELECT 1 FROM zyra_page_members m WHERE m.page_id=p.id AND m.user_id=?) is_admin
                    FROM zyra_pages p WHERE p.privacy='public' OR p.owner_id=? OR EXISTS(SELECT 1 FROM zyra_page_members m WHERE m.page_id=p.id AND m.user_id=?) ORDER BY p.created_at DESC LIMIT 100""",(user['id'],user['id'],user['id'],user['id'])).fetchall()
                self.send_json(200,{'pages':[dict(x) for x in rows]}); return
    return _ZYRA_V530_GET(self)
ZYRAHandler.do_GET=_zyra_v530_get

_ZYRA_V530_POST = ZYRAHandler.do_POST
def _zyra_v530_post(self):
    if self.path in ('/api/social/follow','/api/social/unfollow','/api/social/loops/seen','/api/social/pages/create','/api/social/pages/follow','/api/social/pages/unfollow','/api/social/pages/loop'):
        user=self.current_user()
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)}); return
        now=time.time()
        with connect_db() as db:
            if self.path in ('/api/social/follow','/api/social/unfollow'):
                target=int(payload.get('user_id',0))
                if target==user['id']: self.send_json(400,{'error':'Não podes seguir a tua própria conta.'}); return
                if not db.execute('SELECT 1 FROM auth_users WHERE id=?',(target,)).fetchone(): self.send_json(404,{'error':'Perfil não encontrado.'}); return
                if self.path.endswith('/follow'): db.execute('INSERT OR IGNORE INTO social_follows(follower_id,target_user_id,created_at) VALUES(?,?,?)',(user['id'],target,now))
                else: db.execute('DELETE FROM social_follows WHERE follower_id=? AND target_user_id=?',(user['id'],target))
                self.send_json(200,{'ok':True,'following':self.path.endswith('/follow')}); return
            if self.path == '/api/social/loops/seen':
                lid=int(payload.get('loop_id',0)); kind=payload.get('kind','user')
                if kind=='page':
                    if not db.execute('SELECT 1 FROM zyra_page_loops WHERE id=?',(lid,)).fetchone(): self.send_json(404,{'error':'Loop não encontrado.'}); return
                    db.execute('INSERT OR IGNORE INTO zyra_page_loop_seen(user_id,loop_id,seen_at) VALUES(?,?,?)',(user['id'],lid,now))
                else:
                    if not db.execute('SELECT 1 FROM social_loops WHERE id=?',(lid,)).fetchone(): self.send_json(404,{'error':'Loop não encontrado.'}); return
                    db.execute('INSERT OR IGNORE INTO social_loop_seen(user_id,loop_id,seen_at) VALUES(?,?,?)',(user['id'],lid,now))
                self.send_json(200,{'ok':True}); return
            if self.path == '/api/social/pages/create':
                name=str(payload.get('name','')).strip()[:80]; category=str(payload.get('category','')).strip()[:50]; description=str(payload.get('description','')).strip()[:500]
                if len(name)<3 or not category: self.send_json(400,{'error':'Indica um nome (mínimo 3 caracteres) e uma categoria.'}); return
                cur=db.execute('INSERT INTO zyra_pages(name,category,description,owner_id,created_at) VALUES(?,?,?,?,?)',(name,category,description,user['id'],now))
                db.execute('INSERT INTO zyra_page_members(page_id,user_id,role,joined_at) VALUES(?,?,?,?)',(cur.lastrowid,user['id'],'admin',now))
                self.send_json(201,{'ok':True,'page_id':cur.lastrowid}); return
            if self.path in ('/api/social/pages/follow','/api/social/pages/unfollow'):
                pid=int(payload.get('page_id',0)); page=db.execute('SELECT id FROM zyra_pages WHERE id=?',(pid,)).fetchone()
                if not page: self.send_json(404,{'error':'Página não encontrada.'}); return
                if self.path.endswith('/follow'): db.execute('INSERT OR IGNORE INTO zyra_page_follows(page_id,user_id,created_at) VALUES(?,?,?)',(pid,user['id'],now))
                else: db.execute('DELETE FROM zyra_page_follows WHERE page_id=? AND user_id=?',(pid,user['id']))
                self.send_json(200,{'ok':True,'following':self.path.endswith('/follow')}); return
            if self.path == '/api/social/pages/loop':
                pid=int(payload.get('page_id',0)); caption=str(payload.get('caption','')).strip()[:500]; video=str(payload.get('video','')); mime=str(payload.get('mime_type','video/mp4')).lower()
                admin=db.execute('SELECT 1 FROM zyra_page_members WHERE page_id=? AND user_id=? AND role IN (\'admin\',\'editor\')',(pid,user['id'])).fetchone()
                if not admin: self.send_json(403,{'error':'Só administradores ou editores da Página podem publicar Loops.'}); return
                if mime not in ('video/mp4','video/webm','video/quicktime') or not video.startswith('data:'+mime+';base64,') or len(video.encode('utf-8'))>12*1024*1024: self.send_json(400,{'error':'Vídeo inválido ou demasiado grande (máximo 9 MB).'}); return
                cur=db.execute('INSERT INTO zyra_page_loops(page_id,caption,video_data,mime_type,created_at) VALUES(?,?,?,?,?)',(pid,caption,video,mime,now))
                self.send_json(201,{'ok':True,'loop_id':cur.lastrowid}); return
    return _ZYRA_V530_POST(self)
ZYRAHandler.do_POST=_zyra_v530_post

# UI V5.23.30: Loops em feed vertical, rail de perfis/páginas seguidas e Páginas/Grupos no menu Criar.
_ZYRA_V530_LOOPS_HTML=r"""<section id="loops" class="screen zyra-loops-screen">
 <div class="zyra-loops-heading"><div><h2 class="title">▶ ZYRA <span>Loops</span></h2><p class="small">Vídeos curtos. Diversão sem fim!</p></div><button class="primary" onclick="openLoopFromCreate()">▣ Criar Loop</button></div>
 <div id="zyraLoopStories" class="zyra-loop-stories"><div class="empty">A carregar Loops das contas que segues…</div></div>
 <div id="zyraLoopsFeed" class="zyra-loops-feed"><div class="empty">A carregar vídeos da comunidade…</div></div>
 <input id="loopFileInput" type="file" accept="video/mp4,video/webm,video/quicktime" hidden onchange="uploadLoopFromFeed(this)">
</section>"""
import re as _re530
HTML, _n530 = _re530.subn(r'<section id="loops" class="screen">.*?</section>',_ZYRA_V530_LOOPS_HTML,HTML,count=1,flags=_re530.S)
if _n530 != 1: raise RuntimeError('Não foi possível substituir o ecrã Loops.')
# Evita IDs duplicados do input de vídeo que existia no perfil.
HTML=HTML.replace('<input id="loopFileInput" type="file" accept="video/mp4,video/webm,video/quicktime" hidden onchange="uploadLoop(this)">','')
# Acrescenta Páginas no menu de criação, mantendo as opções originais.
HTML=HTML.replace('<div class="create-choice-grid"><button class="create-choice" onclick="openPhotoComposer()"><span>📷</span><b>Foto / publicação</b></button><button class="create-choice" onclick="openLoopFromCreate()"><span>▶️</span><b>Loop / vídeo</b></button></div>',
"""<div class="create-choice-grid"><button class="create-choice" onclick="openPhotoComposer()"><span>📷</span><b>Foto / publicação</b></button><button class="create-choice" onclick="openLoopFromCreate()"><span>▶️</span><b>Loop / vídeo</b></button><button class="create-choice" onclick="closeModal('createChoiceModal');go('pages')"><span>▣</span><b>Criar Página</b></button><button class="create-choice" onclick="closeModal('createChoiceModal');go('groups');createZYRAGroup()"><span>👥</span><b>Criar Grupo</b></button></div>""")
# Adiciona um ecrã próprio de Páginas antes do ecrã Grupos.
_pages_html=r"""<section id="pages" class="screen zyra-pages-screen"><div class="zyra-pages-heading"><div><h2 class="title">▣ Páginas ZYRA</h2><p class="small">Marcas, projetos, criadores e comunidades.</p></div><button class="primary" onclick="openZYRAPageCreateForm()">＋ Criar Página</button></div><div id="zyraPagesDirectory530"><div class="card"><h3>Descobrir Páginas</h3><input id="zyraPageSearch530" class="field" placeholder="Pesquisar páginas" oninput="filterModuleCards('zyraPagesList530',this.value)"><div id="zyraPagesList530" class="empty">A carregar Páginas…</div></div><div class="card"><h3>As minhas Páginas</h3><div id="zyraMyPages530" class="small">As Páginas que administras aparecerão aqui.</div><input id="zyraPageLoopFile530" type="file" accept="video/mp4,video/webm,video/quicktime" hidden onchange="uploadPageLoop530(this)"></div></div><div id="zyraPageDetail530" class="zyra-page-detail" hidden></div></section>"""
HTML=HTML.replace('<section id="groups" class="screen">',_pages_html+'\n<section id="groups" class="screen">',1)
_ZYRA_V530_JS=r"""<style>
.zyra-loops-heading{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:4px 2px 14px}.zyra-loops-heading .title{margin:0}.zyra-loops-heading .title span{color:#d94bff}.zyra-loop-stories{display:flex;gap:10px;overflow-x:auto;padding:3px 1px 15px;scrollbar-width:none}.zyra-loop-story{flex:0 0 104px;min-height:142px;border:1px solid #6f3989;border-radius:17px;background:linear-gradient(145deg,#27133a,#120b1c);padding:9px 6px;text-align:center;color:white}.zyra-loop-story .zyra-loop-face{width:72px;height:72px;border-radius:50%;margin:0 auto 8px;border:3px solid #8d8793;position:relative;overflow:visible;background:#21152d;display:grid;place-items:center}.zyra-loop-story .zyra-loop-face:after{content:"";position:absolute;width:13px;height:13px;right:-2px;bottom:0;border-radius:50%;background:#85818b;border:2px solid #160d22}.zyra-loop-story.has-new .zyra-loop-face{border-color:#18d66b;box-shadow:0 0 12px #18d66b77}.zyra-loop-story.has-new .zyra-loop-face:after{background:#18d66b;box-shadow:0 0 8px #18d66b}.zyra-loop-face img{width:100%;height:100%;border-radius:50%;object-fit:cover}.zyra-loop-story b{font-size:12px;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.zyra-loops-feed{display:flex;flex-direction:column;gap:15px}.zyra-loop-video-card{position:relative;background:#08050d;border:1px solid #592477;border-radius:20px;overflow:hidden;min-height:350px;box-shadow:0 5px 20px #0008}.zyra-loop-video-card video{width:100%;height:min(72vh,680px);object-fit:cover;display:block;background:#09050f}.zyra-loop-video-overlay{position:absolute;inset:auto 0 0;padding:50px 14px 14px;background:linear-gradient(transparent,#000d);pointer-events:none}.zyra-loop-video-overlay>*{pointer-events:auto}.zyra-loop-author{display:flex;align-items:center;gap:9px;margin-bottom:9px}.zyra-loop-author .avatar{width:42px;height:42px;flex-basis:42px}.zyra-loop-author b{font-size:15px}.zyra-loop-caption{font-size:14px;line-height:1.4;text-shadow:0 1px 3px #000}.zyra-loop-side-actions{position:absolute;right:9px;bottom:105px;display:flex;flex-direction:column;gap:16px;align-items:center}.zyra-loop-side-actions button{background:#140b1d9c;border:1px solid #b64de8;border-radius:50%;width:46px;height:46px;font-size:23px}.zyra-loop-side-actions small{font-size:11px;text-shadow:0 1px 3px #000}.zyra-loop-empty{padding:26px;text-align:center}.zyra-loop-video-card video:focus{outline:0}
</style>
<script>
async function loadZYRALoops530(){const feed=$('zyraLoopsFeed'),rail=$('zyraLoopStories');if(!feed||!rail)return;try{const r=await socialRequest('/api/social/loops/feed');const items=r.loops||[],inds=r.indicators||[];rail.innerHTML=`<button class="zyra-loop-story" onclick="openLoopFromCreate()"><span class="zyra-loop-face">＋</span><b>O teu Loop</b></button>`+inds.map(x=>`<button class="zyra-loop-story ${x.has_new?'has-new':''}" data-kind="${x.kind}" data-id="${Number(x.id)}" onclick="${x.kind==='user'?`viewUserProfile(${Number(x.id)})`:`openZYRAPage530(${Number(x.id)})`}"><span class="zyra-loop-face">${x.avatar?`<img src="${x.avatar}" alt="">`:esc((x.name||'Z').slice(0,1).toUpperCase())}</span><b>${esc(x.name)}</b></button>`).join('');feed.innerHTML=items.length?items.map(x=>`<article class="zyra-loop-video-card" data-loop-kind="${x.page_id?'page':'user'}" data-loop-id="${Number(x.id)}"><video controls playsinline preload="metadata" src="${x.video_data}" onplay="markZYRALoopSeen530(${Number(x.id)},'${x.page_id?'page':'user'}')"></video><div class="zyra-loop-video-overlay"><div class="zyra-loop-author"><span class="avatar">${x.avatar?`<img src="${x.avatar}" alt="">`:esc((x.name||'Z').slice(0,1).toUpperCase())}</span><span><b>${esc(x.name||'Página ZYRA')}</b><small class="small" style="display:block">${esc(x.time||'')} · 🌐 Público</small></span></div><div class="zyra-loop-caption">${esc(x.caption||'')}</div></div><div class="zyra-loop-side-actions"><button class="${x.my_reaction?'on':''}" onclick="reactZYRALoop530(${Number(x.id)},'${x.page_id?'page':'user'}',this)">${x.my_reaction||'♡'}</button><small>${Number(x.reaction_count||0)} Gostos</small><button onclick="commentZYRALoop530(${Number(x.id)},'${x.page_id?'page':'user'}')">○</button><small>${Number(x.comment_count||0)} Comentários</small><button onclick="shareZYRALoop530(${Number(x.id)})">↗</button><small>Partilhar</small></div></article>`).join(''):'<div class="empty zyra-loop-empty">Ainda não há Loops de perfis ou Páginas que segues.<br><br>Segue perfis e Páginas para veres os vídeos aqui.</div>';}catch(e){feed.innerHTML=`<div class="empty">${esc(e.message||'Não foi possível carregar os Loops.')}</div>`}}
async function markZYRALoopSeen530(id,kind){try{await socialRequest('/api/social/loops/seen','POST',{loop_id:id,kind});const card=document.querySelector(`[data-loop-id="${id}"]`);if(card)card.dataset.seen='1';const r=await socialRequest('/api/social/loops/feed');(r.indicators||[]).forEach(x=>{const tile=document.querySelector(`.zyra-loop-story[data-kind="${x.kind}"][data-id="${Number(x.id)}"]`);if(tile)tile.classList.toggle('has-new',!!x.has_new)});}catch(e){}}
async function uploadLoopFromFeed(input){const file=input.files&&input.files[0];if(!file)return;if(!['video/mp4','video/webm','video/quicktime'].includes(file.type)){toast('Escolhe MP4, WebM ou MOV.');input.value='';return}if(file.size>9*1024*1024){toast('O vídeo deve ter no máximo 9 MB.');input.value='';return}try{const video=await new Promise((resolve,reject)=>{const rd=new FileReader();rd.onload=()=>resolve(rd.result);rd.onerror=()=>reject(new Error('Não foi possível ler o vídeo.'));rd.readAsDataURL(file)});const caption=prompt('Descrição do Loop (opcional):')||'';await socialRequest('/api/social/loops','POST',{video,caption,mime_type:file.type});toast('Loop publicado.');await loadZYRALoops530();}catch(e){toast(e.message||'Falha ao publicar.')}finally{input.value=''}}
function shareZYRALoop530(id){const url=location.origin+'/#loop-'+id;if(navigator.share)navigator.share({title:'ZYRA Loop',url}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(url).then(()=>toast('Ligação copiada.')).catch(()=>toast(url));else toast(url)}
async function createZYRAPage530(){const name=prompt('Nome da Página');if(!name)return;const category=prompt('Categoria (ex.: Entretenimento, Criador digital, Negócio)')||'';const description=prompt('Descrição da Página (opcional)')||'';try{await socialRequest('/api/social/pages/create','POST',{name,category,description});toast('Página criada com sucesso.');await loadZYRAPages530()}catch(e){toast(e.message||'Não foi possível criar a Página.')}}
async function loadZYRAPages530(){const box=$('zyraPagesList530'),mine=$('zyraMyPages530');if(!box)return;try{const r=await socialRequest('/api/social/pages');const pages=r.pages||[];box.className=pages.length?'':'empty';box.innerHTML=pages.length?pages.map(p=>`<div class="rowline" data-search="${esc((p.name+' '+p.category+' '+p.description).toLowerCase())}"><span style="flex:1;min-width:0"><b>${esc(p.name)}</b><small class="small" style="display:block">${esc(p.category)} · ${Number(p.followers)} seguidores</small></span>${p.is_admin?`<button onclick=\"choosePageLoop530(${p.id})\">＋ Loop</button>`:p.following?'<button onclick="followZYRAPage530('+p.id+',false)">A seguir</button>':'<button onclick="followZYRAPage530('+p.id+',true)">Seguir</button>'}</div>`).join(''):'Ainda não existem Páginas. Cria a primeira!';if(mine)mine.innerHTML=pages.filter(p=>p.is_admin).map(p=>`<div class="rowline"><b>${esc(p.name)}</b><span class="small">${Number(p.followers)} seguidores</span></div>`).join('')||'Ainda não administras nenhuma Página.'}catch(e){box.textContent=e.message}}
async function followZYRAPage530(id,on){try{await socialRequest('/api/social/pages/'+(on?'follow':'unfollow'),'POST',{page_id:id});await loadZYRAPages530();toast(on?'Agora segues esta Página.':'Deixaste de seguir a Página.')}catch(e){toast(e.message)}}

let zyraSelectedPage530=0;function choosePageLoop530(id){zyraSelectedPage530=Number(id);$('zyraPageLoopFile530')?.click()}async function uploadPageLoop530(input){const file=input.files&&input.files[0];if(!file||!zyraSelectedPage530)return;if(!['video/mp4','video/webm','video/quicktime'].includes(file.type)||file.size>9*1024*1024){toast('Escolhe MP4, WebM ou MOV até 9 MB.');input.value='';return}try{const video=await new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=()=>reject(new Error('Falha ao ler vídeo.'));r.readAsDataURL(file)});const caption=prompt('Descrição do Loop da Página (opcional)')||'';await socialRequest('/api/social/pages/loop','POST',{page_id:zyraSelectedPage530,video,caption,mime_type:file.type});toast('Loop publicado pela Página.');await loadZYRALoops530()}catch(e){toast(e.message||'Não foi possível publicar.')}finally{input.value='';zyraSelectedPage530=0}}
function openZYRAPage530(id){go('pages');loadZYRAPages530();toast('Página selecionada.')} 
async function followZYRAUser530(id,on){try{await socialRequest('/api/social/'+(on?'follow':'unfollow'),'POST',{user_id:id});toast(on?'Agora segues este perfil.':'Deixaste de seguir este perfil.')}catch(e){toast(e.message)}}
const _zyraProfileView530=window.viewUserProfile;window.viewUserProfile=async function(id){if(typeof _zyraProfileView530==='function')await _zyraProfileView530(id);try{const r=await socialRequest('/api/social/follows?user_id='+Number(id));const box=$('publicActions');if(box&&Number(id)!==Number(currentUser?.id)){const old=box.innerHTML;box.innerHTML=old+`<button class="miniAction" onclick="followZYRAUser530(${Number(id)},${!r.following})">${r.following?'✓ A seguir':'＋ Seguir'}</button>`}}catch(e){}};
const _zyraGo530=window.go;window.go=function(id,el){const r=_zyraGo530.apply(this,arguments);if(id==='loops')loadZYRALoops530();if(id==='pages')loadZYRAPages530();return r};
</script>
"""
HTML=HTML.replace('</body></html>',_ZYRA_V530_JS+'</body></html>',1)
HTML=re.sub(r'<title>ZYRA — [^<]+</title>','<title>ZYRA — V5.23.30</title>',HTML,count=1)



_ZYRA_V532_INIT=init_db
def init_db():
    _ZYRA_V532_INIT()
    with connect_db() as db:
        cols={r[1] for r in db.execute('PRAGMA table_info(social_groups)')}
        if 'category' not in cols: db.execute("ALTER TABLE social_groups ADD COLUMN category TEXT NOT NULL DEFAULT 'Geral'")
        if 'rules' not in cols: db.execute("ALTER TABLE social_groups ADD COLUMN rules TEXT NOT NULL DEFAULT ''")
        if 'cover' not in cols: db.execute("ALTER TABLE social_groups ADD COLUMN cover TEXT NOT NULL DEFAULT ''")
        if 'join_approval' not in cols: db.execute("ALTER TABLE social_groups ADD COLUMN join_approval INTEGER NOT NULL DEFAULT 0")
        db.execute("CREATE TABLE IF NOT EXISTS social_group_requests(group_id INTEGER NOT NULL,user_id INTEGER NOT NULL,status TEXT NOT NULL DEFAULT 'pending',created_at REAL NOT NULL,PRIMARY KEY(group_id,user_id),FOREIGN KEY(group_id) REFERENCES social_groups(id) ON DELETE CASCADE,FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE)")

# V5.23.30.1 — interações persistentes dos Loops (reações e comentários).
_ZYRA_V531_INIT=init_db
def init_db():
    _ZYRA_V531_INIT()
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS zyra_loop_reactions(
          user_id INTEGER NOT NULL, loop_kind TEXT NOT NULL DEFAULT 'user', loop_id INTEGER NOT NULL,
          reaction TEXT NOT NULL DEFAULT '❤️', created_at REAL NOT NULL,
          PRIMARY KEY(user_id,loop_kind,loop_id), FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_loop_comments(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, loop_kind TEXT NOT NULL DEFAULT 'user',
          loop_id INTEGER NOT NULL, body TEXT NOT NULL, created_at REAL NOT NULL,
          FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_zyra_loop_comments ON zyra_loop_comments(loop_kind,loop_id,created_at);
        """)

_ZYRA_V531_GET=ZYRAHandler.do_GET
def _zyra_v531_get(self):
    from urllib.parse import urlparse,parse_qs
    parsed=urlparse(self.path); route=parsed.path; q=parse_qs(parsed.query)
    if route=='/api/social/loops/comments':
        user=self.current_user()
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        try: lid=int(q.get('loop_id',['0'])[0]); kind=q.get('kind',['user'])[0]
        except ValueError: self.send_json(400,{'error':'Loop inválido.'}); return
        with connect_db() as db:
            rows=db.execute("SELECT c.id,c.body,c.created_at,u.id user_id,u.name,(SELECT state_json FROM user_states s WHERE s.user_id=u.id) profile_state FROM zyra_loop_comments c JOIN auth_users u ON u.id=c.user_id WHERE c.loop_kind=? AND c.loop_id=? ORDER BY c.created_at ASC LIMIT 100",(kind,lid)).fetchall()
            items=[]
            for r in rows:
                x=dict(r)
                try: x['avatar']=json.loads(x.pop('profile_state') or '{}').get('avatar','')
                except Exception: x['avatar']=''
                x['time']=time.strftime('%d/%m/%Y %H:%M',time.localtime(x['created_at']));items.append(x)
        self.send_json(200,{'comments':items});return
    return _ZYRA_V531_GET(self)
ZYRAHandler.do_GET=_zyra_v531_get

_ZYRA_V531_POST=ZYRAHandler.do_POST
def _zyra_v531_post(self):
    if self.path in ('/api/social/loops/react','/api/social/loops/comment'):
        user=self.current_user()
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'});return
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)});return
        try: lid=int(payload.get('loop_id',0));kind=str(payload.get('kind','user'));kind='page' if kind=='page' else 'user'
        except Exception: self.send_json(400,{'error':'Loop inválido.'});return
        with connect_db() as db:
            exists=db.execute('SELECT 1 FROM '+('zyra_page_loops' if kind=='page' else 'social_loops')+' WHERE id=?',(lid,)).fetchone()
            if not exists: self.send_json(404,{'error':'Loop não encontrado.'});return
            if self.path.endswith('/react'):
                reaction=str(payload.get('reaction','❤️'))[:8]
                old=db.execute('SELECT reaction FROM zyra_loop_reactions WHERE user_id=? AND loop_kind=? AND loop_id=?',(user['id'],kind,lid)).fetchone()
                if old and old['reaction']==reaction: db.execute('DELETE FROM zyra_loop_reactions WHERE user_id=? AND loop_kind=? AND loop_id=?',(user['id'],kind,lid)); active=False
                else: db.execute('INSERT INTO zyra_loop_reactions(user_id,loop_kind,loop_id,reaction,created_at) VALUES(?,?,?,?,?) ON CONFLICT(user_id,loop_kind,loop_id) DO UPDATE SET reaction=excluded.reaction,created_at=excluded.created_at',(user['id'],kind,lid,reaction,time.time()));active=True
                count=db.execute('SELECT COUNT(*) FROM zyra_loop_reactions WHERE loop_kind=? AND loop_id=?',(kind,lid)).fetchone()[0]
                self.send_json(200,{'ok':True,'active':active,'count':count});return
            body=str(payload.get('text','')).strip()
            if not body or len(body)>1000: self.send_json(400,{'error':'O comentário deve ter entre 1 e 1000 caracteres.'});return
            cur=db.execute('INSERT INTO zyra_loop_comments(user_id,loop_kind,loop_id,body,created_at) VALUES(?,?,?,?,?)',(user['id'],kind,lid,body,time.time()))
            count=db.execute('SELECT COUNT(*) FROM zyra_loop_comments WHERE loop_kind=? AND loop_id=?',(kind,lid)).fetchone()[0]
            self.send_json(201,{'ok':True,'comment_id':cur.lastrowid,'count':count});return
    return _ZYRA_V531_POST(self)
ZYRAHandler.do_POST=_zyra_v531_post


# V5.23.30.2 — opções adicionais de grupos e pedidos de adesão a grupos privados.
_ZYRA_V532_GROUP_PREVIOUS_POST=ZYRAHandler.do_POST
def _zyra_v532_post(self):
    if self.path in ('/api/social/groups/create','/api/social/groups/request','/api/social/groups/request-action'):
        user=self.current_user()
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'});return
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)});return
        with connect_db() as db:
            now=time.time()
            if self.path=='/api/social/groups/create':
                name=str(payload.get('name','')).strip()[:80]; description=str(payload.get('description','')).strip()[:500]
                category=str(payload.get('category','Geral')).strip()[:50] or 'Geral'; rules=str(payload.get('rules','')).strip()[:2000]
                privacy=str(payload.get('privacy','public')); cover=str(payload.get('cover',''))
                if len(name)<3: self.send_json(400,{'error':'O nome do grupo deve ter pelo menos 3 caracteres.'});return
                if privacy not in ('public','private'): self.send_json(400,{'error':'Privacidade inválida.'});return
                if cover and (not cover.startswith('data:image/') or len(cover)>5*1024*1024): self.send_json(400,{'error':'Capa inválida ou demasiado grande.'});return
                cur=db.execute('INSERT INTO social_groups(name,description,privacy,owner_id,created_at,category,rules,cover,join_approval) VALUES(?,?,?,?,?,?,?,?,?)',(name,description,privacy,user['id'],now,category,rules,cover,1 if privacy=='private' else 0))
                db.execute('INSERT INTO social_group_members(group_id,user_id,role,joined_at) VALUES(?,?,?,?)',(cur.lastrowid,user['id'],'admin',now))
                self.send_json(201,{'ok':True,'group_id':cur.lastrowid});return
            if self.path=='/api/social/groups/request':
                gid=int(payload.get('group_id',0));g=db.execute('SELECT privacy FROM social_groups WHERE id=?',(gid,)).fetchone()
                if not g: self.send_json(404,{'error':'Grupo não encontrado.'});return
                if g['privacy']!='private': db.execute('INSERT OR IGNORE INTO social_group_members(group_id,user_id,role,joined_at) VALUES(?,?,?,?)',(gid,user['id'],'member',now));self.send_json(200,{'ok':True,'joined':True});return
                db.execute("INSERT INTO social_group_requests(group_id,user_id,status,created_at) VALUES(?,?,'pending',?) ON CONFLICT(group_id,user_id) DO UPDATE SET status='pending',created_at=excluded.created_at",(gid,user['id'],now))
                self.send_json(200,{'ok':True,'requested':True});return
            gid=int(payload.get('group_id',0));target=int(payload.get('user_id',0));action=str(payload.get('action',''))
            admin=db.execute("SELECT 1 FROM social_group_members WHERE group_id=? AND user_id=? AND role='admin'",(gid,user['id'])).fetchone()
            if not admin: self.send_json(403,{'error':'Só os administradores do grupo podem gerir pedidos.'});return
            req=db.execute("SELECT 1 FROM social_group_requests WHERE group_id=? AND user_id=? AND status='pending'",(gid,target)).fetchone()
            if not req: self.send_json(404,{'error':'Pedido pendente não encontrado.'});return
            if action=='approve': db.execute('INSERT OR IGNORE INTO social_group_members(group_id,user_id,role,joined_at) VALUES(?,?,?,?)',(gid,target,'member',now)); status='approved'
            elif action=='reject': status='rejected'
            else: self.send_json(400,{'error':'Ação inválida.'});return
            db.execute('UPDATE social_group_requests SET status=? WHERE group_id=? AND user_id=?',(status,gid,target))
            self.send_json(200,{'ok':True,'status':status});return
    return _ZYRA_V532_GROUP_PREVIOUS_POST(self)
ZYRAHandler.do_POST=_zyra_v532_post

# Append handlers for real Loop reactions and comments to the assembled page.
_ZYRA_V531_UI = r"""
<script>
async function reactZYRALoop530(id,kind,button){try{const r=await socialRequest('/api/social/loops/react','POST',{loop_id:id,kind,reaction:'❤️'});button.classList.toggle('on',r.active);button.textContent=r.active?'❤️':'♡';const small=button.nextElementSibling;if(small)small.textContent=Number(r.count)+' Gostos'}catch(e){toast(e.message||'Não foi possível reagir.')}}
async function commentZYRALoop530(id,kind){const text=prompt('Escreve o teu comentário:');if(!text||!text.trim())return;try{const r=await socialRequest('/api/social/loops/comment','POST',{loop_id:id,kind,text:text.trim()});toast('Comentário publicado.');const small=document.querySelector(`[data-loop-id="${id}"] .zyra-loop-side-actions small:nth-of-type(2)`);if(small)small.textContent=Number(r.count)+' Comentários'}catch(e){toast(e.message||'Não foi possível comentar.')}}
</script>
"""
HTML=HTML.replace('</body></html>',_ZYRA_V531_UI+"\n<script>\nwindow.createZYRAGroup=async function(){const name=prompt('Nome do grupo');if(!name)return;const category=prompt('Categoria (ex.: Anime, Jogos, Escola, Negócios, Geral)','Geral')||'Geral';const description=prompt('Descrição do grupo','')||'';const privacy=confirm('OK = grupo público; Cancelar = grupo privado')?'public':'private';const rules=prompt('Regras do grupo (opcional)','Respeito entre os membros.')||'';try{await socialRequest('/api/social/groups/create','POST',{name,category,description,privacy,rules});await loadZYRAGroups();toast('Grupo criado com as definições escolhidas.')}catch(e){toast(e.message||'Não foi possível criar o grupo.')}};\n</script>\n"+'</body></html>',1)


# ============================================================
# ZYRA V5.23.31 — Centro de transparência, denúncias e violações (preservado)
# Extensão aditiva: mantém as tabelas e os dados anteriores.
# ============================================================
_ZYRA_V531_ADMIN_INIT = init_db
def init_db():
    _ZYRA_V531_ADMIN_INIT()
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS zyra_policy_violations(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER,
          category TEXT NOT NULL,
          severity TEXT NOT NULL DEFAULT 'low',
          description TEXT NOT NULL,
          source_type TEXT NOT NULL DEFAULT 'manual',
          source_id INTEGER,
          status TEXT NOT NULL DEFAULT 'open',
          created_by INTEGER NOT NULL,
          created_at REAL NOT NULL,
          resolved_at REAL,
          FOREIGN KEY(user_id) REFERENCES auth_users(id) ON DELETE SET NULL,
          FOREIGN KEY(created_by) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_zyra_violations_status_time
          ON zyra_policy_violations(status,created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_zyra_violations_user
          ON zyra_policy_violations(user_id,created_at DESC);
        """)

_ZYRA_V531_ADMIN_GET = ZYRAHandler.do_GET
def _zyra_v531_admin_get(self):
    from urllib.parse import urlparse, parse_qs
    route=urlparse(self.path).path
    if route == '/api/social/admin/oversight':
        user=self.current_user()
        if not _zyra_admin_allowed(user):
            self.send_json(403,{'error':'Acesso exclusivo ao proprietário da ZYRA.'}); return
        try:
            with connect_db() as db:
                stats={
                  'users':db.execute('SELECT COUNT(*) FROM auth_users').fetchone()[0],
                  'posts':db.execute('SELECT COUNT(*) FROM social_posts').fetchone()[0],
                  'loops':db.execute('SELECT COUNT(*) FROM social_loops').fetchone()[0],
                  'pages':db.execute('SELECT COUNT(*) FROM zyra_pages').fetchone()[0] if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='zyra_pages'").fetchone() else 0,
                  'groups':db.execute('SELECT COUNT(*) FROM social_groups').fetchone()[0],
                  'reports_pending':db.execute("SELECT COUNT(*) FROM social_reports WHERE status='pending'").fetchone()[0],
                  'reports_total':db.execute('SELECT COUNT(*) FROM social_reports').fetchone()[0],
                  'violations_open':db.execute("SELECT COUNT(*) FROM zyra_policy_violations WHERE status='open'").fetchone()[0],
                  'violations_total':db.execute('SELECT COUNT(*) FROM zyra_policy_violations').fetchone()[0]
                }
                reports=[dict(r) for r in db.execute("""SELECT r.id,r.reason,r.status,r.created_at,
                    reporter.id reporter_id,reporter.name reporter_name,
                    p.id post_id,p.body post_body,owner.id owner_id,owner.name owner_name
                    FROM social_reports r LEFT JOIN auth_users reporter ON reporter.id=r.reporter_id
                    LEFT JOIN social_posts p ON p.id=r.post_id
                    LEFT JOIN auth_users owner ON owner.id=p.user_id
                    ORDER BY CASE WHEN r.status='pending' THEN 0 ELSE 1 END,r.created_at DESC LIMIT 200""").fetchall()]
                violations=[dict(r) for r in db.execute("""SELECT v.id,v.user_id,v.category,v.severity,v.description,
                    v.source_type,v.source_id,v.status,v.created_at,u.name user_name,a.name admin_name
                    FROM zyra_policy_violations v LEFT JOIN auth_users u ON u.id=v.user_id
                    JOIN auth_users a ON a.id=v.created_by ORDER BY v.created_at DESC LIMIT 200""").fetchall()]
                users=[dict(r) for r in db.execute("""SELECT u.id,u.name,u.email,u.created_at,
                    COALESCE(s.status,'active') account_status,
                    (SELECT COUNT(*) FROM social_posts p WHERE p.user_id=u.id) posts,
                    (SELECT COUNT(*) FROM social_loops l WHERE l.user_id=u.id) loops,
                    (SELECT COUNT(*) FROM friendships f WHERE f.user_low=u.id OR f.user_high=u.id) friends,
                    (SELECT COUNT(*) FROM zyra_policy_violations v WHERE v.user_id=u.id) violations
                    FROM auth_users u LEFT JOIN zyra_admin_user_status s ON s.user_id=u.id
                    ORDER BY u.created_at DESC LIMIT 250""").fetchall()]
            self.send_json(200,{'ok':True,'stats':stats,'reports':reports,'violations':violations,'users':users,
                'privacy_note':'Dados de conta e moderação. Palavras-passe, tokens de sessão e conteúdo de mensagens privadas não são expostos no painel.'}); return
        except sqlite3.Error as e:
            self.send_json(500,{'error':'Não foi possível carregar o centro de controlo: '+str(e)}); return
    return _ZYRA_V531_ADMIN_GET(self)
ZYRAHandler.do_GET=_zyra_v531_admin_get

_ZYRA_V531_ADMIN_POST = ZYRAHandler.do_POST
def _zyra_v531_admin_post(self):
    if self.path in ('/api/social/admin/violation','/api/social/admin/violation-action'):
        user=self.current_user()
        if not _zyra_admin_allowed(user):
            self.send_json(403,{'error':'Acesso exclusivo ao proprietário da ZYRA.'}); return
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)}); return
        with connect_db() as db:
            now=time.time()
            if self.path.endswith('/violation'):
                target=int(payload.get('user_id') or 0) or None
                category=str(payload.get('category','Outra')).strip()[:80]
                severity=str(payload.get('severity','low'))
                description=str(payload.get('description','')).strip()[:2000]
                source_type=str(payload.get('source_type','manual'))[:30]
                source_id=int(payload.get('source_id') or 0) or None
                if severity not in ('low','medium','high','critical'):
                    self.send_json(400,{'error':'Nível de gravidade inválido.'}); return
                if not category or len(description)<5:
                    self.send_json(400,{'error':'Indica a categoria e descreve a violação (mínimo 5 caracteres).'}); return
                if target and not db.execute('SELECT 1 FROM auth_users WHERE id=?',(target,)).fetchone():
                    self.send_json(404,{'error':'Utilizador não encontrado.'}); return
                cur=db.execute('INSERT INTO zyra_policy_violations(user_id,category,severity,description,source_type,source_id,status,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?)',
                    (target,category,severity,description,source_type,source_id,'open',user['id'],now))
                db.execute('INSERT INTO zyra_admin_audit(admin_id,action,target_user_id,details,created_at) VALUES(?,?,?,?,?)',
                    (user['id'],'record_violation',target,category+' · '+severity+' · '+description[:300],now))
                self.send_json(201,{'ok':True,'violation_id':cur.lastrowid}); return
            vid=int(payload.get('violation_id') or 0); action=str(payload.get('action',''))
            if action not in ('investigating','resolved','dismissed','open'):
                self.send_json(400,{'error':'Estado de moderação inválido.'}); return
            cur=db.execute('UPDATE zyra_policy_violations SET status=?,resolved_at=? WHERE id=?',
                (action,now if action in ('resolved','dismissed') else None,vid))
            if not cur.rowcount:
                self.send_json(404,{'error':'Registo de violação não encontrado.'}); return
            db.execute('INSERT INTO zyra_admin_audit(admin_id,action,target_user_id,details,created_at) VALUES(?,?,?,?,?)',
                (user['id'],'violation_'+action,None,'Violação #'+str(vid),now))
        self.send_json(200,{'ok':True}); return
    return _ZYRA_V531_ADMIN_POST(self)
ZYRAHandler.do_POST=_zyra_v531_admin_post

_ZYRA_V531_ADMIN_UI=r"""
<style>
.zyra-owner-section{margin:14px 0;padding:14px;border:1px solid #60317a;border-radius:17px;background:linear-gradient(145deg,#21132f,#130b1b)}
.zyra-owner-section h3{margin:0 0 10px;color:#e6b5ff}.zyra-owner-list{max-height:420px;overflow:auto}.zyra-owner-item{padding:11px 3px;border-bottom:1px solid #49305a;font-size:13px}.zyra-owner-item:last-child{border:0}.zyra-owner-item small{display:block;color:#c6afd6;margin-top:4px;overflow-wrap:anywhere}.zyra-owner-actions{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}.zyra-owner-actions button{border:1px solid #754493;border-radius:9px;background:#321d43;color:white;padding:7px 9px;font-size:12px}.zyra-owner-form{display:grid;gap:7px}.zyra-owner-form input,.zyra-owner-form textarea,.zyra-owner-form select{width:100%;background:#100a18;color:white;border:1px solid #65417a;border-radius:10px;padding:10px}.zyra-owner-stat{padding:10px;border:1px solid #58306e;border-radius:12px;background:#1d1029}.zyra-owner-stat b{font-size:10px;color:#d6a5f2;display:block}.zyra-owner-stat strong{font-size:21px}
</style>
<script>
async function loadZYRAOwnerOversight531(){
 const box=$('zyraOwnerOversight531');if(!box)return;box.innerHTML='<div class="empty">A carregar informações de administração…</div>';
 try{const r=await socialRequest('/api/social/admin/oversight');const st=r.stats||{};
 const labels={users:'Utilizadores',posts:'Publicações',loops:'Loops',pages:'Páginas',groups:'Grupos',reports_pending:'Denúncias pendentes',reports_total:'Denúncias totais',violations_open:'Violações em aberto',violations_total:'Violações registadas'};
 box.innerHTML=`<div class="grid">${Object.entries(st).map(([k,v])=>`<div class="zyra-owner-stat"><b>${esc(labels[k]||k)}</b><strong>${Number(v)||0}</strong></div>`).join('')}</div>
 <div class="zyra-owner-section"><h3>Denúncias e reclamações</h3><div class="zyra-owner-list">${(r.reports||[]).map(x=>`<div class="zyra-owner-item"><b>Denúncia #${Number(x.id)} · ${esc(x.status)}</b><small>Denunciante: ${esc(x.reporter_name||'Conta indisponível')} · Utilizador denunciado: ${esc(x.owner_name||'Publicação indisponível')} (#${Number(x.owner_id||0)})</small><small>Motivo: ${esc(x.reason)} · ${new Date(Number(x.created_at)*1000).toLocaleString()}</small><small>Publicação: ${esc(x.post_body||'Conteúdo indisponível').slice(0,240)}</small>${x.status==='pending'?`<div class="zyra-owner-actions"><button onclick="reviewZYRAReport(${Number(x.id)},'reviewed');loadZYRAOwnerOversight531()">Marcar revista</button><button onclick="reviewZYRAReport(${Number(x.id)},'dismissed');loadZYRAOwnerOversight531()">Arquivar</button></div>`:''}</div>`).join('')||'<p class="small">Ainda não existem denúncias.</p>'}</div></div>
 <div class="zyra-owner-section"><h3>Registar violação ou infração</h3><div class="zyra-owner-form"><input id="zyraViolationUser531" type="number" min="1" placeholder="ID do utilizador (opcional)"><input id="zyraViolationCategory531" placeholder="Categoria: assédio, spam, fraude…"><select id="zyraViolationSeverity531"><option value="low">Baixa</option><option value="medium">Média</option><option value="high">Alta</option><option value="critical">Crítica</option></select><textarea id="zyraViolationDescription531" placeholder="Descrição e evidências da violação"></textarea><button class="primary" onclick="recordZYRAViolation531()">Registar ocorrência</button></div></div>
 <div class="zyra-owner-section"><h3>Registo de violações</h3><div class="zyra-owner-list">${(r.violations||[]).map(v=>`<div class="zyra-owner-item"><b>#${Number(v.id)} · ${esc(v.category)} · ${esc(v.severity.toUpperCase())}</b><small>Conta: ${esc(v.user_name||'Não identificada')} (#${Number(v.user_id||0)}) · Estado: ${esc(v.status)} · Registado por ${esc(v.admin_name||'Admin')}</small><small>${esc(v.description)} · ${new Date(Number(v.created_at)*1000).toLocaleString()}</small><div class="zyra-owner-actions"><button onclick="changeZYRAViolation531(${v.id},'investigating')">Investigar</button><button onclick="changeZYRAViolation531(${v.id},'resolved')">Resolver</button><button onclick="changeZYRAViolation531(${v.id},'dismissed')">Arquivar</button></div></div>`).join('')||'<p class="small">Nenhuma violação registada.</p>'}</div></div>
 <div class="zyra-owner-section"><h3>Informações das contas</h3><input id="zyraOwnerUserSearch531" class="field" placeholder="Pesquisar por nome ou e-mail" oninput="filterZYRAOwnerUsers531()"><div class="zyra-owner-list" id="zyraOwnerUsers531">${(r.users||[]).map(u=>`<div class="zyra-owner-item" data-owner-search="${esc((u.name+' '+u.email).toLowerCase())}"><b>${esc(u.name)}</b><small>ID #${Number(u.id)} · ${esc(u.email)} · Estado: ${esc(u.account_status)}</small><small>Conta criada: ${new Date(Number(u.created_at)*1000).toLocaleDateString()} · ${Number(u.posts)} publicações · ${Number(u.loops)} Loops · ${Number(u.friends)} amizades · ${Number(u.violations)} violações</small></div>`).join('')}</div></div>
 <p class="small">${esc(r.privacy_note||'Acesso restrito ao proprietário. Todas as consultas e ações administrativas devem ser auditáveis.')}</p>`;
 }catch(e){box.innerHTML=`<div class="empty">${esc(e.message||'Falha ao carregar o painel de controlo.')}</div>`}
}
function filterZYRAOwnerUsers531(){const q=($('zyraOwnerUserSearch531')?.value||'').toLowerCase();document.querySelectorAll('#zyraOwnerUsers531 [data-owner-search]').forEach(x=>x.style.display=x.dataset.ownerSearch.includes(q)?'':'none')}
async function recordZYRAViolation531(){const user_id=Number($('zyraViolationUser531')?.value||0)||null;const category=$('zyraViolationCategory531')?.value.trim();const severity=$('zyraViolationSeverity531')?.value;const description=$('zyraViolationDescription531')?.value.trim();try{await socialRequest('/api/social/admin/violation','POST',{user_id,category,severity,description});toast('Ocorrência registada.');await loadZYRAOwnerOversight531()}catch(e){toast(e.message||'Não foi possível registar a ocorrência.')}}
async function changeZYRAViolation531(violation_id,action){try{await socialRequest('/api/social/admin/violation-action','POST',{violation_id,action});toast('Registo atualizado.');await loadZYRAOwnerOversight531()}catch(e){toast(e.message||'Não foi possível atualizar o registo.')}}
const zyraOwnerOpenAdmin531=window.openZYRAAdmin;
window.openZYRAAdmin=async function(){if(typeof zyraOwnerOpenAdmin531==='function')await zyraOwnerOpenAdmin531();const panel=$('zyraStatsPanel')||$('zyraAdminPanel');if(!panel)return;if(panel.querySelector('#zyraOwnerOversight531')){await loadZYRAOwnerOversight531();return}const holder=document.createElement('div');holder.id='zyraOwnerOversight531';panel.appendChild(holder);await loadZYRAOwnerOversight531()};
</script>
"""
HTML=HTML.replace('</body></html>',_ZYRA_V531_ADMIN_UI+'</body></html>',1)
HTML=re.sub(r'<title>.*?</title>','<title>ZYRA — V5.23.31</title>',HTML,count=1,flags=re.I)





# ============================================================
# ZYRA V5.23.32 — acesso, recuperação de palavra-passe e criação guiada (autenticação original preservada)
# Incremental: mantém a base de dados anterior e as rotas existentes.
# ============================================================
_ZYRA_V532_AUTH_INIT = init_db
def init_db():
    _ZYRA_V532_AUTH_INIT()
    with connect_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS zyra_password_resets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token_hash TEXT NOT NULL UNIQUE,
            expires_at REAL NOT NULL,
            used_at REAL,
            created_at REAL NOT NULL
        )""")
init_db()

_ZYRA_V532_AUTH_PREVIOUS_POST = ZYRAHandler.do_POST
def _zyra_v532_auth_post(self):
    if self.path == '/api/auth/password-reset/request':
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)}); return
        email=str(payload.get('email','')).strip().lower()
        if not email or len(email)>254 or '@' not in email:
            self.send_json(400,{'error':'Indica um e-mail válido.'}); return
        with connect_db() as db:
            row=db.execute('SELECT id,name,email FROM auth_users WHERE email=? COLLATE NOCASE',(email,)).fetchone()
            # Resposta neutra para não revelar se existe uma conta.
            if not row:
                self.send_json(200,{'ok':True,'message':'Se existir uma conta com esse e-mail, receberás instruções.'}); return
            token=secrets.token_urlsafe(32)
            token_hash=hashlib.sha256(token.encode()).hexdigest()
            now=time.time()
            db.execute('UPDATE zyra_password_resets SET used_at=? WHERE user_id=? AND used_at IS NULL',(now,row['id']))
            db.execute('INSERT INTO zyra_password_resets(user_id,token_hash,expires_at,created_at) VALUES(?,?,?,?)',(row['id'],token_hash,now+1800,now))
        public_url=os.environ.get('ZYRA_PUBLIC_URL','').strip().rstrip('/')
        if public_url and not public_url.startswith(('https://','http://')):
            public_url='https://'+public_url
        smtp_host=os.environ.get('SMTP_HOST','').strip()
        smtp_user=os.environ.get('SMTP_USER','').strip()
        smtp_pass=(os.environ.get('SMTP_PASSWORD') or os.environ.get('SMTP_PASS','')).strip()
        smtp_from=os.environ.get('SMTP_FROM',smtp_user).strip()
        try:
            smtp_port=int(os.environ.get('SMTP_PORT','587'))
        except (TypeError,ValueError):
            self.send_json(503,{'error':'SMTP_PORT inválida. Usa 587 (STARTTLS) ou 465 (SSL).'}); return
        if not (public_url and smtp_host and smtp_user and smtp_pass and smtp_from and 1 <= smtp_port <= 65535):
            self.send_json(503,{'error':'A recuperação ainda não está configurada. Confirma SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD (ou SMTP_PASS), SMTP_FROM e ZYRA_PUBLIC_URL no Railway.'}); return
        with connect_db() as db:
            row=db.execute('SELECT id,email FROM auth_users WHERE email=? COLLATE NOCASE',(email,)).fetchone()
            # Resposta neutra para não revelar se existe uma conta.
            if not row:
                self.send_json(200,{'ok':True,'message':'Se existir uma conta com esse e-mail, receberás instruções.'}); return
            token=secrets.token_urlsafe(32)
            token_hash=hashlib.sha256(token.encode()).hexdigest()
            now=time.time()
            db.execute('UPDATE zyra_password_resets SET used_at=? WHERE user_id=? AND used_at IS NULL',(now,row['id']))
            db.execute('INSERT INTO zyra_password_resets(user_id,token_hash,expires_at,created_at) VALUES(?,?,?,?)',(row['id'],token_hash,now+1800,now))
        reset_url=public_url+'/?reset_token='+token
        try:
            msg=EmailMessage(); msg['Subject']='Recuperar palavra-passe da ZYRA'; msg['From']=smtp_from; msg['To']=email
            msg.set_content('Recebemos um pedido para alterar a palavra-passe da tua conta ZYRA.\n\nAbre esta ligação (válida por 30 minutos):\n'+reset_url+'\n\nSe não foste tu, ignora esta mensagem.')
            context=ssl.create_default_context()
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_host,smtp_port,timeout=20,context=context) as server:
                    server.login(smtp_user,smtp_pass)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host,smtp_port,timeout=20) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(smtp_user,smtp_pass)
                    server.send_message(msg)
        except Exception as smtp_error:
            print('[ZYRA_PASSWORD_RESET] Falha SMTP:', type(smtp_error).__name__)
            self.send_json(503,{'error':'Não foi possível enviar o e-mail. Confirma o servidor, a porta e as credenciais SMTP no Railway.'}); return
        self.send_json(200,{'ok':True,'message':'Se existir uma conta com esse e-mail, receberás instruções.'}); return
    if self.path == '/api/auth/password-reset/confirm':
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)}); return
        token=str(payload.get('token','')).strip(); new_password=str(payload.get('new_password',''))
        if len(token)<20 or len(new_password)<8 or len(new_password)>128:
            self.send_json(400,{'error':'Ligação inválida ou palavra-passe fora dos limites (8 a 128 caracteres).'}); return
        token_hash=hashlib.sha256(token.encode()).hexdigest(); now=time.time()
        with connect_db() as db:
            row=db.execute('SELECT id,user_id FROM zyra_password_resets WHERE token_hash=? AND used_at IS NULL AND expires_at>?',(token_hash,now)).fetchone()
            if not row: self.send_json(400,{'error':'Esta ligação expirou ou já foi utilizada. Solicita outra recuperação.'}); return
            salt,digest=password_record(new_password)
            db.execute('UPDATE auth_users SET password_hash=?,password_salt=? WHERE id=?',(digest,salt,row['user_id']))
            db.execute('UPDATE zyra_password_resets SET used_at=? WHERE user_id=? AND used_at IS NULL',(now,row['user_id']))
        self.send_json(200,{'ok':True,'message':'Palavra-passe alterada. Já podes iniciar sessão.'}); return
    return _ZYRA_V532_AUTH_PREVIOUS_POST(self)
ZYRAHandler.do_POST=_zyra_v532_auth_post

_ZYRA_V532_AUTH_UI = r"""
<style>
.auth-password-wrap{position:relative;display:flex;align-items:center}
.auth-password-wrap .auth-input{padding-right:58px}
.auth-eye{position:absolute;right:7px;top:50%;transform:translateY(-50%);border:1px solid #69427f;background:#291638;color:#f4dfff;border-radius:10px;padding:7px 10px;font-size:13px}
.auth-forgot{display:block;margin:10px auto 4px;background:none;border:0;color:#d78aff;text-decoration:underline;font-size:13px}
.auth-reset-panel{margin-top:12px;padding:13px;border:1px solid #60317a;border-radius:14px;background:#1a1025}
</style>
<script>
(function(){
 function installAuthExtras(){
  const pass=document.getElementById('authPassword');
  if(pass&&!document.getElementById('zyraAuthEye')){
   const wrap=document.createElement('div');wrap.className='auth-password-wrap';pass.parentNode.insertBefore(wrap,pass);wrap.appendChild(pass);
   const eye=document.createElement('button');eye.type='button';eye.id='zyraAuthEye';eye.className='auth-eye';eye.textContent='Mostrar';eye.setAttribute('aria-label','Mostrar palavra-passe');
   eye.addEventListener('click',()=>{const show=pass.type==='password';pass.type=show?'text':'password';eye.textContent=show?'Ocultar':'Mostrar';eye.setAttribute('aria-label',show?'Ocultar palavra-passe':'Mostrar palavra-passe')});wrap.appendChild(eye);
  }
  // O botão de recuperação é parte fixa do HTML, sem inserção dinâmica.
 }
 window.zyraRequestPasswordReset=async function(ev){
  if(ev){ev.preventDefault();ev.stopPropagation();}
  const email=(document.getElementById('authEmail')?.value||'').trim();
  if(!email){toast('Escreve primeiro o teu e-mail.');document.getElementById('authEmail')?.focus();return}
  const button=document.getElementById('zyraForgotPassword');
  if(button){button.disabled=true;button.textContent='A enviar instruções...';}
  try{
   const r=await fetch('/api/auth/password-reset/request',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})});
   const d=await r.json();
   if(!r.ok)throw new Error(d.error||'Não foi possível pedir a recuperação.');
   toast(d.message||'Se a conta existir, receberás instruções por e-mail.');
  }catch(e){
   toast(e.message||'Falha ao pedir recuperação. Tenta novamente.');
   console.error('[ZYRA_PASSWORD_RESET_UI]',e);
  }finally{
   if(button){button.disabled=false;button.textContent='Esqueceste-te da palavra-passe?';}
  }
 };
 function checkResetToken(){const token=new URLSearchParams(location.search).get('reset_token');if(!token)return;
  const box=document.createElement('div');box.className='auth-reset-panel';box.innerHTML='<b>Definir nova palavra-passe</b><input id="zyraResetNewPass" class="auth-input" type="password" minlength="8" maxlength="128" placeholder="Nova palavra-passe"><input id="zyraResetConfirmPass" class="auth-input" type="password" minlength="8" maxlength="128" placeholder="Confirmar palavra-passe"><button id="zyraResetSubmit" class="auth-submit" type="button">Guardar nova palavra-passe</button>';
  const card=document.querySelector('.auth-card');if(card)card.appendChild(box);
  box.querySelector('#zyraResetSubmit').onclick=async()=>{const a=box.querySelector('#zyraResetNewPass').value,b=box.querySelector('#zyraResetConfirmPass').value;if(a.length<8){toast('Usa pelo menos 8 caracteres.');return}if(a!==b){toast('As palavras-passe não coincidem.');return}try{const r=await fetch('/api/auth/password-reset/confirm',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token,new_password:a})});const d=await r.json();if(!r.ok)throw new Error(d.error||'Não foi possível alterar.');toast(d.message);history.replaceState({},'',location.pathname);box.remove()}catch(e){toast(e.message)}};
 }
 const startAuthExtras=()=>{
  installAuthExtras();
  const forgot=document.getElementById('zyraForgotPassword');
  if(forgot&&!forgot.dataset.zyraBound){
   forgot.dataset.zyraBound='1';
   forgot.addEventListener('click',window.zyraRequestPasswordReset);
  }
  checkResetToken();
 };
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',startAuthExtras,{once:true});else startAuthExtras();
})();
</script>
"""
HTML=HTML.replace('</body></html>',_ZYRA_V532_AUTH_UI+'</body></html>',1)
HTML=re.sub(r'<title>.*?</title>','<title>ZYRA — V5.23.36</title>',HTML,count=1,flags=re.I)

HTML=re.sub(r'<title>.*?</title>','<title>ZYRA — V5.23.36</title>',HTML,count=1,flags=re.I)

HTML=re.sub(r'<title>.*?</title>','<title>ZYRA — V5.23.36</title>',HTML,count=1,flags=re.I)


# ZYRA V5.23.37 — histórias reais e criação completa de grupos.
HTML = HTML.replace('</body></html>', r"""
<style id="zyra-stories-groups-v52337">
.story{position:relative;flex:0 0 112px;width:112px;height:164px;border-radius:18px;overflow:hidden;background:#241331;border:2px solid #8b20ff;box-shadow:0 5px 18px #0005}
.story img{width:100%;height:100%;object-fit:cover;display:block}
.story .story-shade{position:absolute;inset:45% 0 0;background:linear-gradient(transparent,#000d)}
.story strong{z-index:2;max-width:95px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.story .story-ring{position:absolute;z-index:2;top:8px;left:8px;width:35px;height:35px;border-radius:50%;border:2px solid #e83dcc;background:#160d22;display:grid;place-items:center;font-weight:800}
.story.story-unseen{border-color:#23d875}.story.story-own{border-color:#9c45e9}
.story.story-add{display:grid;place-items:center;background:linear-gradient(145deg,#251238,#100a18)}
.story-add .add-circle{position:absolute;left:10px;top:10px;width:35px;height:35px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#8424ff,#ed35c7);font-size:25px}
.story-view-content{min-height:48vh;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:12px;text-align:center}
.story-view-content img{max-width:100%;max-height:58vh;object-fit:contain;border-radius:13px}
.story-view-text{font-size:19px;line-height:1.45;white-space:pre-wrap;overflow-wrap:anywhere}
.story-view-head{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px}
.story-progress{height:4px;border-radius:5px;background:#ffffff35;overflow:hidden;margin:0 0 12px}
.story-progress>span{display:block;height:100%;background:#ed35c7}
#zyraStoryAudience{width:100%;margin:7px 0 10px}
.zyra-group-form-grid{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.zyra-group-form-grid>*{min-width:0}
.zyra-group-cover-preview{height:130px;border-radius:15px;border:1px dashed #9b53c4;background:linear-gradient(120deg,#28133d,#7622a5,#d52bb8);background-size:cover;background-position:center;display:grid;place-items:center;color:white;margin:8px 0}
.zyra-group-form label{display:block;font-size:12px;color:#cdb6dd;margin:8px 0 3px}
.zyra-group-form .field{margin:3px 0}
@media(max-width:390px){.story{flex-basis:100px;width:100px;height:150px}.zyra-group-form-grid{grid-template-columns:1fr}}
</style>
<script id="zyra-stories-groups-v52337-js">
(function(){
  const $z=id=>document.getElementById(id);
  let storyGroups=[],storyGroupIndex=0,storyItemIndex=0;
  function zEsc(v){return typeof esc==='function'?esc(String(v??'')):String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
  async function compressImage(file,maxSide=1440,quality=.78){
    if(!file||!file.type||!file.type.startsWith('image/'))throw new Error('Escolhe uma fotografia válida.');
    let bitmap;
    if(window.createImageBitmap) bitmap=await createImageBitmap(file);
    else bitmap=await new Promise((resolve,reject)=>{const im=new Image(),u=URL.createObjectURL(file);im.onload=()=>{URL.revokeObjectURL(u);resolve(im)};im.onerror=()=>{URL.revokeObjectURL(u);reject(new Error('Não foi possível abrir a imagem.'))};im.src=u});
    const scale=Math.min(1,maxSide/Math.max(bitmap.width,bitmap.height));
    const canvas=document.createElement('canvas');canvas.width=Math.max(1,Math.round(bitmap.width*scale));canvas.height=Math.max(1,Math.round(bitmap.height*scale));
    const ctx=canvas.getContext('2d');ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);
    if(bitmap.close)bitmap.close();
    return canvas.toDataURL('image/jpeg',quality);
  }
  function openStoryCreate(){
    const modal=$z('storyModal');if(!modal){toast('O formulário de histórias não está disponível.');return}
    modal.classList.add('show');
    const file=$z('storyFile');if(file){file.accept='image/*';file.removeAttribute('capture')}
    const text=$z('storyText');if(text)text.placeholder='O que queres partilhar durante 24 horas?';
    if(!$z('zyraStoryAudience')){
      const label=document.createElement('label');label.textContent='Quem pode ver esta história?';label.style.cssText='display:block;margin-top:10px;font-size:13px;color:#d9c3e8';
      const sel=document.createElement('select');sel.id='zyraStoryAudience';sel.className='field';
      sel.innerHTML='<option value="friends">Amigos</option><option value="public">Público</option><option value="private">Só eu</option>';
      const actions=modal.querySelector('.modalactions');if(actions)modal.querySelector('.modal').insertBefore(label,actions);if(actions)modal.querySelector('.modal').insertBefore(sel,actions);
      const note=document.createElement('p');note.className='small';note.textContent='As histórias desaparecem automaticamente após 24 horas.';if(actions)modal.querySelector('.modal').insertBefore(note,actions);
    }
  }
  async function loadStories(){
    const rail=$z('stories');if(!rail)return;
    try{
      const response=await socialRequest('/api/social/stories');
      const items=Array.isArray(response.stories)?response.stories:[];
      const byUser=new Map();
      items.forEach(st=>{const id=Number(st.user_id);if(!byUser.has(id))byUser.set(id,[]);byUser.get(id).push(st)});
      storyGroups=Array.from(byUser.entries()).map(([uid,stories])=>({uid,stories:stories.sort((a,b)=>Number(a.created_at)-Number(b.created_at)),name:stories[0].name||'Membro ZYRA',avatar:stories[0].avatar||'',own:(Number(currentUser?.id)===uid||Number(stories[0]?.page_id||0)===(Number(localStorage.getItem('zyra_active_page_id')||0)||0)),unseen:stories.some(x=>!x.viewed)}));
      storyGroups.sort((a,b)=>Number(b.own)-Number(a.own));
      rail.replaceChildren();
      const add=document.createElement('button');add.type='button';add.className='story story-add';add.innerHTML='<span class="add-circle">＋</span><strong>Adicionar história</strong>';add.onclick=openStoryCreate;rail.appendChild(add);
      storyGroups.forEach((g,idx)=>{
        const card=document.createElement('button');card.type='button';card.className='story '+(g.own?'story-own':g.unseen?'story-unseen':'');
        if(g.stories[0].media_data){const im=document.createElement('img');im.src=g.stories[g.stories.length-1].media_data;im.alt='História de '+g.name;card.appendChild(im)}
        const shade=document.createElement('span');shade.className='story-shade';card.appendChild(shade);
        const ring=document.createElement('span');ring.className='story-ring';ring.textContent=g.avatar?'':(g.name.trim()[0]||'Z').toUpperCase();
        if(g.avatar){ring.textContent='';const av=document.createElement('img');av.src=g.avatar;av.alt='';ring.appendChild(av);av.style.cssText='width:100%;height:100%;border-radius:50%;object-fit:cover'}
        card.appendChild(ring);
        const name=document.createElement('strong');name.textContent=g.own?'A tua história':g.name;card.appendChild(name);
        card.onclick=()=>openStoryGroup(idx,0);rail.appendChild(card);
      });
    }catch(e){rail.innerHTML='<div class="small" style="padding:10px">Não foi possível carregar histórias. '+zEsc(e.message||'')+'</div>'}
  }
  function ensureStoryViewer(){
    let modal=$z('viewModal');if(!modal)return null;
    let box=$z('zyraStoryViewerBox');
    if(!box){box=document.createElement('div');box.id='zyraStoryViewerBox';box.innerHTML='<div class="story-progress"><span id="zyraStoryProgress"></span></div><div class="story-view-head"><b id="zyraStoryAuthor">História</b><button type="button" class="miniAction" id="zyraStoryClose">Fechar ✕</button></div><div class="story-view-content" id="zyraStoryContent"></div><div class="modalactions"><button type="button" id="zyraStoryPrev">Anterior</button><button type="button" id="zyraStoryNext" class="primary">Seguinte</button></div>';const old=$z('storyViewer');if(old)old.replaceWith(box);else modal.querySelector('.modal').prepend(box);$z('zyraStoryClose').onclick=()=>closeModal('viewModal');$z('zyraStoryPrev').onclick=()=>stepStory(-1);$z('zyraStoryNext').onclick=()=>stepStory(1)}
    return box;
  }
  async function openStoryGroup(groupIndex,itemIndex){
    storyGroupIndex=groupIndex;storyItemIndex=itemIndex;const g=storyGroups[groupIndex];if(!g)return;
    const box=ensureStoryViewer();if(!box)return;
    const st=g.stories[itemIndex];if(!st)return;
    const content=$z('zyraStoryContent');content.replaceChildren();
    $z('zyraStoryAuthor').textContent=g.name+(g.own?' · A tua história':'');
    $z('zyraStoryProgress').style.width=((itemIndex+1)/g.stories.length*100)+'%';
    if(st.media_data){const im=document.createElement('img');im.src=st.media_data;im.alt='Fotografia da história';content.appendChild(im)}
    if(st.body){const tx=document.createElement('div');tx.className='story-view-text';tx.textContent=st.body;content.appendChild(tx)}
    if(!st.media_data&&!st.body){const tx=document.createElement('div');tx.className='story-view-text';tx.textContent='História sem conteúdo.';content.appendChild(tx)}
    $z('zyraStoryPrev').disabled=(groupIndex===0&&itemIndex===0);
    $z('zyraStoryNext').textContent=(itemIndex<g.stories.length-1||groupIndex<storyGroups.length-1)?'Seguinte':'Fechar';
    $z('viewModal').classList.add('show');
    if(!g.own&&!st.viewed){try{await socialRequest('/api/social/stories/view','POST',{story_id:Number(st.id)});st.viewed=1;const card=$z('stories')?.children[groupIndex+1];if(card)card.classList.remove('story-unseen')}catch(e){console.warn('Story view:',e.message)}}
  }
  function stepStory(delta){
    const g=storyGroups[storyGroupIndex];if(!g)return;
    let ni=storyItemIndex+delta,ng=storyGroupIndex;
    if(ni>=g.stories.length){ng++;ni=0}
    if(ni<0){ng--;ni=ng>=0?storyGroups[ng].stories.length-1:0}
    if(ng<0||ng>=storyGroups.length){closeModal('viewModal');return}
    openStoryGroup(ng,ni);
  }
  async function addStory(){
    const text=($z('storyText')?.value||'').trim(),file=$z('storyFile')?.files?.[0],audience=$z('zyraStoryAudience')?.value||'friends';
    if(!text&&!file){toast('Escreve algo ou escolhe uma fotografia.');return}
    try{
      const media=file?await compressImage(file):'';
      if(media.length>7*1024*1024)throw new Error('A fotografia ainda está muito grande. Escolhe outra imagem.');
      await socialRequest('/api/social/stories/create','POST',{text,media,media_type:media?'image':'text',audience});
      if($z('storyText'))$z('storyText').value='';if($z('storyFile'))$z('storyFile').value='';
      closeModal('storyModal');toast('História publicada! Ficará disponível durante 24 horas.');await loadStories();
    }catch(e){toast(e.message||'Não foi possível publicar a história.')}
  }
  function viewStory(value){
    const id=Number(value);
    if(id){for(let i=0;i<storyGroups.length;i++){const j=storyGroups[i].stories.findIndex(x=>Number(x.id)===id);if(j>=0)return openStoryGroup(i,j)}}
    const match=storyGroups.findIndex(g=>g.name===String(value));if(match>=0)return openStoryGroup(match,0);
    toast('Esta história já não está disponível. Atualiza a lista e tenta novamente.');
  }
  function createGroupModal(){
    let back=$z('zyraGroupCreateModal');if(back){back.classList.add('show');return}
    back=document.createElement('div');back.id='zyraGroupCreateModal';back.className='modalback';back.innerHTML='<div class="modal zyra-group-form"><h2>＋ Criar grupo ZYRA</h2><p class="small">Cria um espaço para reunir pessoas com os mesmos interesses.</p><div id="zyraGroupCoverPreview" class="zyra-group-cover-preview">Imagem de capa do grupo</div><label>Fotografia de capa (opcional)</label><input id="zyraGroupCoverFile" class="field" type="file" accept="image/*"><label>Nome do grupo *</label><input id="zyraGroupName" class="field" maxlength="80" placeholder="Ex.: Cine Animes br"><div class="zyra-group-form-grid"><div><label>Categoria</label><select id="zyraGroupCategory" class="field"><option>Anime</option><option>Entretenimento</option><option>Tecnologia</option><option>Educação</option><option>Jogos</option><option>Comunidade</option><option>Negócios</option><option>Geral</option></select></div><div><label>Privacidade</label><select id="zyraGroupPrivacy" class="field"><option value="public">Público</option><option value="private">Privado</option></select></div></div><label>Descrição</label><textarea id="zyraGroupDescription" class="field" maxlength="500" placeholder="Explica o objetivo do grupo e o que os membros podem encontrar."></textarea><label>Regras do grupo</label><textarea id="zyraGroupRules" class="field" maxlength="2000" placeholder="1. Respeitar os membros&#10;2. Não fazer spam&#10;3. Publicar conteúdos relacionados com o tema."></textarea><p class="small">Nos grupos privados, a entrada depende de aprovação do administrador.</p><div class="modalactions"><button type="button" id="zyraGroupCancel">Cancelar</button><button type="button" class="primary" id="zyraGroupSubmit">Criar grupo</button></div></div>';
    back.addEventListener('click',ev=>{if(ev.target===back)back.classList.remove('show')});document.body.appendChild(back);
    $z('zyraGroupCancel').onclick=()=>back.classList.remove('show');
    $z('zyraGroupCoverFile').onchange=async ev=>{const f=ev.target.files?.[0];if(!f)return;try{const d=await compressImage(f,1280,.76);$z('zyraGroupCoverPreview').style.backgroundImage='url('+d+')';$z('zyraGroupCoverPreview').textContent='';$z('zyraGroupCoverPreview').dataset.image=d}catch(e){toast(e.message)}};
    $z('zyraGroupSubmit').onclick=async()=>{
      const name=$z('zyraGroupName').value.trim();if(name.length<3){toast('O nome deve ter pelo menos 3 caracteres.');return}
      const btn=$z('zyraGroupSubmit');btn.disabled=true;btn.textContent='A criar…';
      try{const payload={name,category:$z('zyraGroupCategory').value,privacy:$z('zyraGroupPrivacy').value,description:$z('zyraGroupDescription').value.trim(),rules:$z('zyraGroupRules').value.trim(),cover:$z('zyraGroupCoverPreview').dataset.image||''};await socialRequest('/api/social/groups/create','POST',payload);back.classList.remove('show');toast('Grupo criado com sucesso!');if(typeof loadZYRAGroups==='function')await loadZYRAGroups()}
      catch(e){toast(e.message||'Não foi possível criar o grupo.')}
      finally{btn.disabled=false;btn.textContent='Criar grupo'}
    };
    back.classList.add('show');
  }
  window.openStoryCreate=openStoryCreate;window.addStory=addStory;window.renderStories=loadStories;window.loadZYRAStories=loadStories;window.viewStory=viewStory;window.createZYRAGroup=createGroupModal;
  const oldGo=window.go;if(typeof oldGo==='function')window.go=function(id){const out=oldGo.apply(this,arguments);if(id==='home')loadStories();return out};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>{loadStories().catch(()=>{})},{once:true});else loadStories().catch(()=>{});
  const app=$z('zyraApp');if(app&&window.MutationObserver){new MutationObserver(()=>{if(app.classList.contains('authenticated'))loadStories()}).observe(app,{attributes:true,attributeFilter:['class']})}
})();
</script>
""" + '</body></html>', 1)
HTML = re.sub(r'<title>.*?</title>', '<title>ZYRA — V5.23.40</title>', HTML, count=1, flags=re.I)
HTML = HTML.replace('</body></html>', '<style id="zyra-groups-navigation-v52338">\n#zyraGroupsList{display:grid;grid-template-columns:1fr;gap:10px;background:transparent;border:0;padding:0}\n.zyra-group-card{display:flex;align-items:center;gap:12px;padding:11px;border:1px solid #49245f;border-radius:17px;background:linear-gradient(120deg,#21122f,#130b1d);text-align:left;width:100%;min-width:0}\n.zyra-group-card:active{transform:scale(.99)}.zyra-group-thumb{width:62px;height:62px;flex:0 0 62px;border-radius:14px;background:linear-gradient(135deg,#7820b8,#e735c6);background-size:cover;background-position:center;display:grid;place-items:center;font-size:26px;font-weight:900;overflow:hidden}\n.zyra-group-card-main{min-width:0;flex:1}.zyra-group-card-main b{display:block;font-size:15px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.zyra-group-card-main small{display:block;color:#c4afd4;font-size:12px;margin-top:5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.zyra-group-open{border:0;border-radius:18px;padding:9px 12px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:700}\n.zyra-groups-toolbar{display:flex;gap:8px;overflow-x:auto;padding:4px 0 12px}.zyra-groups-toolbar button{white-space:nowrap;border:1px solid #55316a;border-radius:22px;padding:9px 14px;background:#21132e;color:#eadcf4}.zyra-groups-toolbar button.active{background:linear-gradient(100deg,#801bff,#e52ac5);border-color:transparent;color:#fff}\n.zyra-group-detail{padding:0!important;overflow:hidden}.zyra-group-cover{height:170px;background:linear-gradient(120deg,#35104e,#8b20ff,#ed35c7);background-size:cover;background-position:center;position:relative}.zyra-group-back{position:absolute;top:12px;left:12px;border:0;border-radius:22px;background:#100a18d9;padding:9px 13px}.zyra-group-head{padding:15px}.zyra-group-head h2{margin:0 0 7px;font-size:24px}.zyra-group-meta{color:#c8b3d8;font-size:13px}.zyra-group-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:13px}.zyra-group-tabs{display:flex;gap:7px;overflow-x:auto;padding:0 14px 13px;border-bottom:1px solid #49245f}.zyra-group-tabs button{white-space:nowrap;border:0;border-radius:18px;background:#2a1a38;padding:9px 13px;color:#eadcf4}.zyra-group-tabs button.active{background:linear-gradient(100deg,#801bff,#e52ac5)}.zyra-group-composer{margin:14px;padding:13px;border:1px solid #4d2a61;border-radius:17px;background:#1a1025}.zyra-group-composer textarea{min-height:75px}.zyra-group-post{margin:12px 14px;padding:14px;border:1px solid #48265c;border-radius:17px;background:#1a1025}.zyra-group-post p{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.45}.zyra-group-section-title{font-size:19px;margin:18px 14px 9px}.zyra-group-message{margin:12px 14px;padding:13px;border:1px solid #48265c;border-radius:16px;background:#150d20}\n</style>\n<script id="zyra-groups-navigation-v52338-js">\n(function(){\n const $g=id=>document.getElementById(id);\n let groupMode=\'mine\',activeGroupTab=\'posts\',activeGroupId=0;\n const escG=v=>typeof esc===\'function\'?esc(String(v??\'\')):String(v??\'\').replace(/[&<>"\']/g,c=>({\'&\':\'&amp;\',\'<\':\'&lt;\',\'>\':\'&gt;\',\'"\':\'&quot;\',"\'":\'&#39;\'}[c]));\n function groupListShell(){\n   const screen=$g(\'groups\');if(!screen)return;\n   let toolbar=$g(\'zyraGroupsToolbar\');if(!toolbar){toolbar=document.createElement(\'div\');toolbar.id=\'zyraGroupsToolbar\';toolbar.className=\'zyra-groups-toolbar\';const list=$g(\'zyraGroupsList\');const parent=list?.parentElement;if(parent)parent.insertBefore(toolbar,list)}\n   toolbar.innerHTML=`<button class="${groupMode===\'mine\'?\'active\':\'\'}" onclick="zyraSetGroupMode(\'mine\')">👥 Os meus grupos</button><button class="${groupMode===\'discover\'?\'active\':\'\'}" onclick="zyraSetGroupMode(\'discover\')">⌕ Descobrir</button><button class="${groupMode===\'posts\'?\'active\':\'\'}" onclick="zyraSetGroupMode(\'posts\')">▤ Publicações</button>`;\n }\n window.zyraSetGroupMode=function(mode){groupMode=mode;groupListShell();loadZYRAGroups()};\n window.loadZYRAGroups=async function(){\n   const box=$g(\'zyraGroupsList\'),detail=$g(\'zyraGroupDetail\');if(!box)return;\n   if(detail){detail.style.display=\'none\';detail.innerHTML=\'\'}box.style.display=\'grid\';groupListShell();box.innerHTML=\'<div class="empty">A carregar grupos…</div>\';\n   try{\n     const r=await socialRequest(\'/api/social/groups\');let groups=Array.isArray(r.groups)?r.groups:[];\n     window.zyraGroupCache=groups;\n     if(groupMode===\'mine\')groups=groups.filter(g=>g.joined||Number(g.owner_id)===Number(currentUser?.id));\n     else if(groupMode===\'discover\')groups=groups.filter(g=>!g.joined&&Number(g.owner_id)!==Number(currentUser?.id));\n     box.className=groups.length?\'\':\'empty\';\n     if(!groups.length){box.innerHTML=groupMode===\'mine\'?\'Ainda não participas em grupos. Cria o teu primeiro grupo ou descobre comunidades.\':\'Ainda não há outros grupos disponíveis. Podes criar o primeiro!\';return}\n     box.innerHTML=groups.map(g=>`<button type="button" class="zyra-group-card" onclick="openZYRAGroup(${Number(g.id)})"><span class="zyra-group-thumb" style="${g.cover?`background-image:url(\'${String(g.cover).replace(/\'/g,\'%27\')}\')`:\'\'}">${g.cover?\'\':escG((g.name||\'Z\').slice(0,1).toUpperCase())}</span><span class="zyra-group-card-main"><b>${escG(g.name)}</b><small>${escG(g.category||\'Comunidade\')} · ${Number(g.members||0)} membros</small><small>${g.privacy===\'private\'?\'🔒 Privado\':\'🌐 Público\'} · ${g.joined?\'Já participas\':\'Ver grupo\'}</small></span><span class="zyra-group-open">Abrir</span></button>`).join(\'\');\n   }catch(e){box.className=\'empty\';box.textContent=\'Não foi possível carregar os grupos: \'+(e.message||\'erro desconhecido\')}\n };\n window.openZYRAGroup=async function(id){\n   const box=$g(\'zyraGroupDetail\'),list=$g(\'zyraGroupsList\'),toolbar=$g(\'zyraGroupsToolbar\');if(!box)return;\n   activeGroupId=Number(id);if(list)list.style.display=\'none\';if(toolbar)toolbar.style.display=\'none\';box.style.display=\'block\';box.className=\'module-card zyra-group-detail\';box.innerHTML=\'<div class="empty">A abrir grupo…</div>\';\n   try{\n     const r=await socialRequest(\'/api/social/groups/detail?id=\'+activeGroupId),g=r.group;if(!g)throw new Error(\'Grupo não encontrado.\');\n     const cover=g.cover?`background-image:url(\'${String(g.cover).replace(/\'/g,\'%27\')}\')`:\'\';\n     const canPost=!!g.joined;\n     box.innerHTML=`<div class="zyra-group-cover" style="${cover}"><button class="zyra-group-back" onclick="closeZYRAGroup()">← Voltar aos grupos</button></div><div class="zyra-group-head"><h2>${escG(g.name)}</h2><div class="zyra-group-meta">${g.privacy===\'private\'?\'🔒 Grupo privado\':\'🌐 Grupo público\'} · ${Number(g.members||0)} membros · ${escG(g.category||\'Geral\')}</div><p>${escG(g.description||\'Bem-vindo à comunidade \'+g.name+\'.\')}</p><div class="zyra-group-actions">${canPost?\'<span class="pill">✓ És membro</span>\':(g.privacy===\'private\'?`<button class="primary" onclick="requestZYRAGroup(${activeGroupId})">Pedir para participar</button>`:`<button class="primary" onclick="joinZYRAGroup(${activeGroupId});setTimeout(()=>openZYRAGroup(${activeGroupId}),500)">＋ Participar</button>`)}<button class="pill" onclick="shareZYRAGroup(${activeGroupId},\'${escG(g.name).replace(/\'/g,\'\\\\\\\'\')}\')">↗ Convidar / Partilhar</button></div></div><div class="zyra-group-tabs"><button class="${activeGroupTab===\'posts\'?\'active\':\'\'}" onclick="zyraGroupTab(\'posts\')">Publicações</button><button class="${activeGroupTab===\'photos\'?\'active\':\'\'}" onclick="zyraGroupTab(\'photos\')">Fotos</button><button class="${activeGroupTab===\'notices\'?\'active\':\'\'}" onclick="zyraGroupTab(\'notices\')">Avisos</button><button class="${activeGroupTab===\'events\'?\'active\':\'\'}" onclick="zyraGroupTab(\'events\')">Eventos</button><button class="${activeGroupTab===\'chat\'?\'active\':\'\'}" onclick="zyraGroupTab(\'chat\')">Conversa</button></div><div id="zyraGroupTabContent"></div>`;\n     renderGroupTab(g,r);\n   }catch(e){box.innerHTML=`<button class="pill" onclick="closeZYRAGroup()">← Voltar</button><div class="empty">${escG(e.message||\'Não foi possível abrir este grupo.\')}</div>`}\n };\n function renderGroupTab(g,r){\n   const target=$g(\'zyraGroupTabContent\');if(!target)return;\n   if(activeGroupTab===\'posts\'){\n     target.innerHTML=`${g.joined?`<div class="zyra-group-composer"><b>Partilha com o grupo</b><textarea id="groupPostText" class="field" placeholder="O que queres partilhar com os membros?"></textarea><button class="primary" onclick="publishGroupPost(${Number(g.id)})">Publicar</button></div>`:\'<div class="empty" style="margin:14px">Participa no grupo para poderes publicar.</div>\'}<h3 class="zyra-group-section-title">Novas publicações</h3>${(r.posts||[]).length?(r.posts||[]).map(p=>`<article class="zyra-group-post"><b>${escG(p.name)}</b><small class="small" style="display:block">${escG(p.created_at||\'\')}</small><p>${escG(p.body)}</p></article>`).join(\'\'):\'<div class="empty" style="margin:14px">Ainda não há publicações. Sê a primeira pessoa a partilhar algo!</div>\'}`;\n   }else if(activeGroupTab===\'chat\'){\n     target.innerHTML=`<h3 class="zyra-group-section-title">💬 Conversa do grupo</h3><div class="zyra-group-message">${(r.messages||[]).length?(r.messages||[]).slice().reverse().map(m=>`<div class="rowline"><div><b>${escG(m.name)}</b><p>${escG(m.body)}</p></div></div>`).join(\'\'):\'Ainda não há mensagens. Começa a conversa!\'}</div>${g.joined?`<div class="zyra-group-composer"><textarea id="groupMessageText" class="field" placeholder="Escreve uma mensagem para os membros…"></textarea><button class="primary" onclick="sendGroupMessage(${Number(g.id)})">Enviar mensagem</button></div>`:\'\'}`;\n   }else{\n     const label={photos:\'Fotografias\',notices:\'Avisos\',events:\'Eventos\'}[activeGroupTab];target.innerHTML=`<div class="empty" style="margin:14px"><b>${label}</b><p>Esta área será ativada quando a ZYRA tiver as ferramentas próprias de ${label.toLowerCase()} para grupos. As publicações e a conversa já estão disponíveis.</p></div>`;\n   }\n }\n window.zyraGroupTab=function(tab){activeGroupTab=tab;openZYRAGroup(activeGroupId)};\n window.closeZYRAGroup=function(){const box=$g(\'zyraGroupDetail\'),list=$g(\'zyraGroupsList\'),toolbar=$g(\'zyraGroupsToolbar\');if(box){box.style.display=\'none\';box.innerHTML=\'\'}if(list)list.style.display=\'grid\';if(toolbar)toolbar.style.display=\'flex\';loadZYRAGroups()};\n window.requestZYRAGroup=async function(id){try{await socialRequest(\'/api/social/groups/request\',\'POST\',{group_id:Number(id)});toast(\'Pedido enviado ao administrador.\')}catch(e){toast(e.message||\'Não foi possível enviar o pedido.\')}};\n window.shareZYRAGroup=function(id,name){const url=location.origin+\'/#group-\'+Number(id);if(navigator.share)navigator.share({title:\'Grupo \'+name,text:\'Entra no grupo da ZYRA\',url}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(url).then(()=>toast(\'Ligação do grupo copiada.\')).catch(()=>toast(url));else toast(url)};\n window.publishGroupPost=async function(id){const el=$g(\'groupPostText\'),text=(el?.value||\'\').trim();if(!text){toast(\'Escreve algo antes de publicar.\');return}try{await socialRequest(\'/api/social/groups/post\',\'POST\',{group_id:Number(id),text});toast(\'Publicação adicionada!\');await openZYRAGroup(id)}catch(e){toast(e.message||\'Não foi possível publicar.\')}};\n window.sendGroupMessage=async function(id){const el=$g(\'groupMessageText\'),text=(el?.value||\'\').trim();if(!text){toast(\'Escreve uma mensagem.\');return}try{await socialRequest(\'/api/social/groups/message\',\'POST\',{group_id:Number(id),text});toast(\'Mensagem enviada!\');activeGroupTab=\'chat\';await openZYRAGroup(id)}catch(e){toast(e.message||\'Não foi possível enviar.\')}};\n const oldJoin=window.joinZYRAGroup;window.joinZYRAGroup=async function(id){try{if(typeof oldJoin===\'function\')await oldJoin(id);else await socialRequest(\'/api/social/groups/join\',\'POST\',{group_id:Number(id)});await loadZYRAGroups()}catch(e){toast(e.message||\'Não foi possível participar.\')}};\n})();\n</script>\n' + '</body></html>', 1)
HTML = re.sub(r'<title>.*?</title>', '<title>ZYRA — V5.23.40</title>', HTML, count=1, flags=re.I)

HTML = HTML.replace('</body></html>', r'''<style id="zyra-groups-immersive-v52340">
body.zyra-group-fullscreen{padding:0!important;overflow:hidden}
body.zyra-group-fullscreen .top,body.zyra-group-fullscreen .bottom{display:none!important}
body.zyra-group-fullscreen #groups{display:block!important;position:fixed;inset:0;z-index:60;overflow-y:auto;padding:0!important;background:#08040e}
body.zyra-group-fullscreen #zyraGroupDetail{display:block!important;min-height:100dvh;margin:0!important;border:0!important;border-radius:0!important;padding:0 0 24px!important;background:#100918}
body.zyra-group-fullscreen .zyra-group-cover{height:clamp(190px,34vh,300px);border-radius:0!important}
body.zyra-group-fullscreen .zyra-group-tabs{position:sticky;top:0;z-index:4;background:#130b1d;padding:10px 8px;box-shadow:0 5px 16px #0006}
.zyra-group-camera{display:inline-grid;place-items:center;width:44px;height:44px;border-radius:50%;border:1px solid #a84aff;background:linear-gradient(135deg,#8120ff,#e52ac5);box-shadow:0 0 16px #a52cff55}
.zyra-group-camera svg{width:22px;height:22px;stroke:white;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.zyra-group-post-actions{display:flex;gap:10px;border-top:1px solid #432254;padding-top:10px;margin-top:10px;flex-wrap:wrap}
.zyra-group-post-actions button{background:#2a1838;border:0;border-radius:20px;padding:9px 13px;color:#eee}
.zyra-group-post img{display:block;width:100%;max-height:440px;object-fit:contain;background:#08040e;border-radius:12px;margin-top:10px}
.zyra-group-admin{margin:12px;padding:14px;border:1px solid #56306b;border-radius:18px;background:#1a1025}
</style>
<script id="zyra-groups-immersive-v52340">
(function(){
 const $=id=>document.getElementById(id); let gid=0;
 const oldOpen=window.openZYRAGroup, oldClose=window.closeZYRAGroup;
 if(typeof oldOpen==='function') window.openZYRAGroup=async function(id){gid=Number(id);document.body.classList.add('zyra-group-fullscreen');await oldOpen.apply(this,arguments);enhance();};
 if(typeof oldClose==='function') window.closeZYRAGroup=function(){document.body.classList.remove('zyra-group-fullscreen');return oldClose.apply(this,arguments)};
 function enhance(){
  const root=$('zyraGroupTabContent'); if(!root)return;
  const composer=root.querySelector('.zyra-group-composer');
  if(composer&&!$('groupPostPhoto')){const row=document.createElement('div');row.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:8px';row.innerHTML='<label class="zyra-group-camera" title="Adicionar fotografia"><svg viewBox="0 0 24 24"><path d="M4 7h3l1.5-2h7L17 7h3a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1Z"/><circle cx="12" cy="13" r="3.5"/></svg><input id="groupPostPhoto" type="file" accept="image/*,video/*" hidden></label><span id="groupPhotoName" class="small">Fotografia</span><button class="primary" id="groupPublishPhoto">Publicar</button>';composer.appendChild(row);const input=$('groupPostPhoto');input.onchange=()=>{$('groupPhotoName').textContent=input.files[0]?.name||'Fotografia'};$('groupPublishPhoto').onclick=()=>publishWithPhoto();}
 }
 async function publishWithPhoto(){const text=$('groupPostText')?.value.trim()||'',file=$('groupPostPhoto')?.files?.[0];let media='',media_type='';if(file){if(!file.type.startsWith('image/')&&!file.type.startsWith('video/')){toast('Escolhe uma fotografia ou vídeo.');return}if(file.size>7*1024*1024){toast('O ficheiro deve ter menos de 7 MB.');return}media_type=file.type;media=await new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(String(r.result));r.onerror=reject;r.readAsDataURL(file)})}if(!text&&!media){toast('Escreve algo ou escolhe uma fotografia/Loop.');return}try{await socialRequest('/api/social/groups/post','POST',{group_id:gid,text,media,media_type});await openZYRAGroup(gid);toast('Publicação adicionada.')}catch(e){toast(e.message||'Não foi possível publicar.')}}
 window.addEventListener('click',e=>{const b=e.target.closest('[data-zyra-group-like]');if(b)like(Number(b.dataset.zyraGroupLike));});
 async function like(pid){try{await socialRequest('/api/social/groups/post/like','POST',{post_id:pid});await openZYRAGroup(gid)}catch(e){toast(e.message||'Não foi possível reagir.')}}
 window.zyraGroupComment=async function(pid){const el=$('zyraGroupComment'+pid),text=el?.value.trim();if(!text)return;try{await socialRequest('/api/social/groups/post/comment','POST',{post_id:pid,text});await openZYRAGroup(gid)}catch(e){toast(e.message||'Não foi possível comentar.')}};
 window.zyraGroupAdminAction=async function(action,uid,pid){if(!confirm('Confirmas esta ação?'))return;try{await socialRequest('/api/social/groups/admin','POST',{group_id:gid,action,user_id:uid||0,post_id:pid||0});await openZYRAGroup(gid);toast('Ação concluída.')}catch(e){toast(e.message||'Ação não permitida.')}};
 const mo=new MutationObserver(()=>{if(document.body.classList.contains('zyra-group-fullscreen'))enhance()});mo.observe(document.body,{childList:true,subtree:true});
})();
</script>''' + '</body></html>', 1)

# V5.23.40 — likes, comentários e painel real de administração dos grupos.
HTML = HTML.replace('</body></html>', r'''<script id="zyra-group-interactions-v52340">
(function(){
 const oldOpen=window.openZYRAGroup;let active=0;
 const $=id=>document.getElementById(id);
 async function refreshGroup(){
  const r=await socialRequest('/api/social/groups/detail?id='+active),g=r.group,root=$('zyraGroupTabContent');if(!root)return;
  const posts=root.querySelectorAll('.zyra-group-post');
  (r.posts||[]).forEach((p,i)=>{const card=posts[i];if(!card||card.dataset.zyraEnhanced)return;card.dataset.zyraEnhanced='1';
   if(p.image_data&&!card.querySelector('[data-zyra-media]')){let media;if((p.media_type||'').startsWith('video/')){media=document.createElement('video');media.controls=true;media.preload='none';media.playsInline=true}else{media=document.createElement('img');media.alt='Fotografia da publicação'}media.dataset.zyraMedia='1';media.src=p.image_data;media.style.cssText='display:block;width:100%;max-height:440px;object-fit:contain;background:#08040e;border-radius:12px;margin-top:10px';card.append(media)}
   const actions=document.createElement('div');actions.className='zyra-group-post-actions';
   const like=document.createElement('button');like.textContent=(p.liked?'💜 Gostaste':'♡ Gostar')+' · '+p.likes;like.onclick=async()=>{try{await socialRequest('/api/social/groups/post/like','POST',{post_id:p.id});await oldOpen(active);setTimeout(refreshGroup,100)}catch(e){toast(e.message||'Erro ao reagir.')}};
   const comment=document.createElement('button');comment.textContent='💬 Comentar · '+p.comments;comment.onclick=()=>card.querySelector('input')?.focus();actions.append(like,comment);
   if(g.my_role==='admin'){const del=document.createElement('button');del.textContent='Remover publicação';del.onclick=async()=>{if(!confirm('Remover esta publicação?'))return;try{await socialRequest('/api/social/groups/admin','POST',{group_id:active,action:'delete_post',post_id:p.id});await oldOpen(active);setTimeout(refreshGroup,100)}catch(e){toast(e.message)}};actions.append(del)}
   card.append(actions);
   (p.comments_list||[]).forEach(c=>{const line=document.createElement('div');line.className='zyra-group-comment';const b=document.createElement('b');b.textContent=c.name+' ';line.append(b,document.createTextNode(c.body));card.append(line)});
   const form=document.createElement('div');form.className='commentform';form.style.marginTop='9px';const input=document.createElement('input');input.placeholder='Escreve um comentário…';const send=document.createElement('button');send.textContent='Enviar';send.onclick=async()=>{const text=input.value.trim();if(!text)return;try{await socialRequest('/api/social/groups/post/comment','POST',{post_id:p.id,text});await oldOpen(active);setTimeout(refreshGroup,100)}catch(e){toast(e.message||'Erro ao comentar.')}};form.append(input,send);card.append(form);
  });
  if(g.my_role==='admin'&&!root.querySelector('[data-zyra-admin]')){const bar=document.querySelector('.zyra-group-actions');if(bar){const btn=document.createElement('button');btn.className='pill';btn.textContent='⚙ Administração';btn.dataset.zyraAdmin='1';btn.onclick=()=>adminPanel(r);bar.append(btn)}}
 }
 function adminPanel(r){const root=$('zyraGroupTabContent');if(!root)return;root.innerHTML='';const panel=document.createElement('section');panel.className='zyra-group-admin';const h=document.createElement('h3');h.textContent='⚙ Administração do grupo';panel.append(h);const info=document.createElement('p');info.className='small';info.textContent='O criador é administrador. Aqui podes promover moderadores, remover membros e moderar publicações.';panel.append(info);
  (r.members||[]).forEach(m=>{const row=document.createElement('div');row.className='rowline';const name=document.createElement('div');name.style.flex='1';const b=document.createElement('b');b.textContent=m.name;const small=document.createElement('small');small.className='small';small.textContent=m.role==='admin'?'Administrador':m.role==='moderator'?'Moderador':'Membro';name.append(b,small);row.append(name);if(m.role!=='admin'){const mod=document.createElement('button');mod.className='pill';mod.textContent=m.role==='moderator'?'Retirar moderação':'Tornar moderador';mod.onclick=()=>adminAction(m.role==='moderator'?'remove_moderator':'make_moderator',m.user_id);const rem=document.createElement('button');rem.className='pill';rem.textContent='Remover';rem.onclick=()=>adminAction('remove_member',m.user_id);row.append(mod,rem)}panel.append(row)});root.append(panel);
 }
 async function adminAction(action,uid){if(!confirm('Confirmas esta ação?'))return;try{await socialRequest('/api/social/groups/admin','POST',{group_id:active,action,user_id:uid});const r=await socialRequest('/api/social/groups/detail?id='+active);adminPanel(r);toast('Administração atualizada.')}catch(e){toast(e.message||'Ação não permitida.')}}
 if(typeof oldOpen==='function')window.openZYRAGroup=async function(id){active=Number(id);await oldOpen.apply(this,arguments);setTimeout(()=>refreshGroup().catch(e=>console.warn(e)),120)};
})();
</script></body></html>''', 1)


# V5.23.41 — entrada imersiva dos grupos: garante que a navegação global desaparece.
HTML = HTML.replace('</body></html>', r'''<style id="zyra-group-fullscreen-v52341">
body.zyra-group-fullscreen{padding:0!important;margin:0!important;overflow:hidden!important}
body.zyra-group-fullscreen .top,body.zyra-group-fullscreen .bottom,
body.zyra-group-fullscreen header.top,body.zyra-group-fullscreen nav.bottom{display:none!important;visibility:hidden!important;height:0!important;min-height:0!important;overflow:hidden!important}
body.zyra-group-fullscreen #groups{display:block!important;position:fixed!important;inset:0!important;width:100vw!important;height:100dvh!important;max-width:none!important;z-index:99999!important;overflow-y:auto!important;overscroll-behavior:contain;background:#08040e!important;padding:0!important;margin:0!important}
body.zyra-group-fullscreen #zyraGroupDetail{display:block!important;position:relative!important;width:100%!important;max-width:none!important;min-height:100dvh!important;margin:0!important;border:0!important;border-radius:0!important;padding:0 0 calc(24px + env(safe-area-inset-bottom))!important;background:#100918!important;overflow:visible!important}
body.zyra-group-fullscreen #zyraGroupsList,body.zyra-group-fullscreen #zyraGroupsToolbar{display:none!important}
body.zyra-group-fullscreen .zyra-group-cover{height:clamp(190px,34vh,300px)!important;border-radius:0!important}
body.zyra-group-fullscreen .zyra-group-tabs{position:sticky!important;top:0!important;z-index:8!important;background:#130b1d!important;padding:10px 8px!important}
</style>
</body></html>''', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.41</title>', HTML, count=1)

# V5.23.42 — experiência de grupo imersiva inspirada na referência enviada.
HTML = HTML.replace('</body></html>', r'''<style id="zyra-group-experience-v52342">
body.zyra-group-fullscreen{padding:0!important;overflow:hidden!important}
body.zyra-group-fullscreen .top,body.zyra-group-fullscreen .bottom{display:none!important}
body.zyra-group-fullscreen #groups{display:block!important;position:fixed!important;inset:0!important;width:100vw!important;height:100dvh!important;max-width:none!important;margin:0!important;padding:0!important;z-index:999999!important;overflow-y:auto!important;overscroll-behavior:contain;background:#090510!important}
body.zyra-group-fullscreen #zyraGroupDetail{display:block!important;width:100%!important;max-width:none!important;min-height:100dvh!important;margin:0!important;padding:0 0 calc(28px + env(safe-area-inset-bottom))!important;border:0!important;border-radius:0!important;background:#100918!important;overflow:visible!important}
.zyra-group-appbar{height:62px;position:sticky;top:0;z-index:30;display:flex;align-items:center;gap:12px;padding:0 14px;background:#12091df2;backdrop-filter:blur(16px);border-bottom:1px solid #4b2361}
.zyra-group-appbar button{width:40px;height:40px;border:0;border-radius:50%;background:#281438;color:#fff;font-size:22px;display:grid;place-items:center;flex:0 0 40px}
.zyra-group-appbar .zyra-group-appname{min-width:0;flex:1;font-size:17px;font-weight:850;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.zyra-group-appbar .zyra-group-appname small{display:block;font-size:10px;color:#c9afd9;font-weight:500}
.zyra-group-cover{height:clamp(190px,34vh,310px)!important;border-radius:0!important;background-size:cover!important;background-position:center!important;position:relative!important}
.zyra-group-cover:after{content:"";position:absolute;inset:35% 0 0;background:linear-gradient(transparent,#09051099);pointer-events:none}
.zyra-group-head{padding:18px 17px 15px!important;background:linear-gradient(180deg,#1c1029,#130b1d)!important}
.zyra-group-head h2{font-size:clamp(24px,6vw,30px)!important;margin:0 0 8px!important;line-height:1.12}
.zyra-group-meta{font-size:13px!important;color:#d4c1e1!important}
.zyra-group-head>p{font-size:15px;line-height:1.45;color:#f0e7f5;margin:11px 0 14px}
.zyra-group-actions{display:flex;gap:9px;align-items:center;flex-wrap:wrap;margin-top:14px!important}
.zyra-group-actions .pill,.zyra-group-actions .primary{min-height:43px}
.zyra-group-tabs{position:sticky!important;top:62px!important;z-index:20!important;display:flex!important;gap:7px!important;overflow-x:auto!important;padding:11px 12px!important;background:#120a1cf5!important;border-bottom:1px solid #4b2361!important;scrollbar-width:none}
.zyra-group-tabs button{flex:0 0 auto;min-height:40px;padding:9px 15px!important;border-radius:22px!important;background:#281638!important;border:1px solid #4a2a5d!important;color:#e9d9f3!important;font-weight:700}
.zyra-group-tabs button.active{background:linear-gradient(100deg,#801bff,#e52ac5)!important;border-color:transparent!important;color:white!important}
.zyra-group-composer{margin:15px 13px!important;padding:14px!important;border-radius:20px!important;background:#1b1028!important;border:1px solid #593071!important}
.zyra-group-composer>b{display:block;font-size:17px;margin-bottom:10px}
.zyra-group-composer textarea{width:100%;min-height:82px!important;border-radius:16px!important;background:#100918!important;border:1px solid #513464!important;color:white!important;padding:13px!important}
.zyra-group-camera-row{display:flex;align-items:center;gap:10px;margin-top:10px}
.zyra-group-camera{width:48px;height:46px;border-radius:15px;border:1px solid #9b43d0;background:linear-gradient(135deg,#7d1cff,#e32ac5);display:grid;place-items:center;box-shadow:0 0 16px #9d36d955}
.zyra-group-camera svg{width:24px;height:24px;stroke:white;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.zyra-group-camera-label{font-size:12px;color:#cdb9da;flex:1}
.zyra-group-publish{min-height:44px;padding:10px 20px!important}
.zyra-group-post{margin:13px!important;padding:15px!important;border-radius:19px!important;background:#1a1026!important;border:1px solid #4c2a61!important}
.zyra-group-post-actions{display:flex;gap:8px;flex-wrap:wrap;padding-top:11px;margin-top:10px;border-top:1px solid #422451}
.zyra-group-post-actions button{border:0;border-radius:20px;background:#2a1938;color:#f3e8fa;padding:9px 13px}
.zyra-group-comment{font-size:13px;padding:7px 9px;margin-top:7px;border-radius:12px;background:#251532;color:#eee}
.zyra-group-admin{margin:14px;padding:15px;border:1px solid #713d8e;border-radius:18px;background:#1c1029}
@media(min-width:760px){body.zyra-group-fullscreen #zyraGroupDetail{max-width:900px!important;margin:0 auto!important}.zyra-group-cover{height:300px!important}}
</style>
</body></html>''', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.42</title>', HTML, count=1)


# V5.23.43 — atualização segura da capa do grupo pelo administrador.
_ZYRA_V52343_PREVIOUS_POST = ZYRAHandler.do_POST
def _zyra_v52343_post(self):
    if self.path == '/api/social/groups/cover':
        user = self.current_user()
        if not user:
            self.send_json(401, {'error':'Inicia sessão para continuar.'}); return
        try:
            payload = self.read_json()
            gid = int(payload.get('group_id') or 0)
            cover = str(payload.get('cover') or '')
            if not cover.startswith('data:image/') or len(cover.encode('utf-8')) > 5*1024*1024:
                self.send_json(400, {'error':'Imagem inválida ou demasiado grande. Escolhe uma fotografia mais pequena.'}); return
            with connect_db() as db:
                group = db.execute('SELECT id FROM social_groups WHERE id=?',(gid,)).fetchone()
                if not group:
                    self.send_json(404, {'error':'Grupo não encontrado.'}); return
                admin = db.execute("SELECT 1 FROM social_group_members WHERE group_id=? AND user_id=? AND role='admin'",(gid,user['id'])).fetchone()
                if not admin:
                    self.send_json(403, {'error':'Só o administrador do grupo pode alterar a fotografia de capa.'}); return
                db.execute('UPDATE social_groups SET cover=? WHERE id=?',(cover,gid))
            self.send_json(200, {'ok':True,'message':'Fotografia de capa atualizada.'}); return
        except (ValueError, TypeError) as e:
            self.send_json(400, {'error':'Pedido inválido: '+str(e)}); return
        except Exception:
            traceback.print_exc()
            self.send_json(500, {'error':'Não foi possível atualizar a capa.'}); return
    return _ZYRA_V52343_PREVIOUS_POST(self)
ZYRAHandler.do_POST = _zyra_v52343_post


# V5.23.43 — botão para substituir a fotografia de capa nas ferramentas de administração.
HTML = HTML.replace('</body></html>', r'''<style id="zyra-group-cover-edit-v52343">
.zyra-cover-edit{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:10px 0 16px;padding:12px;border:1px solid #60327a;border-radius:15px;background:#241332}
.zyra-cover-edit button{border:0;border-radius:22px;padding:10px 15px;background:linear-gradient(100deg,#801bff,#e52ac5);font-weight:750}
.zyra-cover-edit small{color:#cdb9da}
</style>
<script id="zyra-group-cover-edit-v52343-js">
(function(){
 const originalOpen=window.openZYRAGroup;
 const $=id=>document.getElementById(id);
 function addCoverEditor(panel){
   if(!panel||panel.querySelector('.zyra-cover-edit'))return;
   const box=document.createElement('div');box.className='zyra-cover-edit';
   const input=document.createElement('input');input.type='file';input.accept='image/*';input.hidden=true;
   const button=document.createElement('button');button.type='button';button.textContent='📷 Alterar fotografia de capa';
   const hint=document.createElement('small');hint.textContent='Só o administrador pode alterar a capa.';
   button.onclick=()=>input.click();
   input.onchange=async()=>{
     const file=input.files&&input.files[0];if(!file)return;
     if(!file.type.startsWith('image/')){toast('Escolhe uma fotografia válida.');input.value='';return;}
     try{
       let data=await compressImage(file,1280,.72);
       if(data.length>4.8*1024*1024)throw new Error('A imagem continua demasiado grande. Escolhe outra fotografia.');
       button.disabled=true;button.textContent='A atualizar…';
       await socialRequest('/api/social/groups/cover','POST',{group_id:Number(window.zyraActiveGroupId||0),cover:data});
       toast('Fotografia de capa atualizada!');
       if(typeof window.openZYRAGroup==='function')await window.openZYRAGroup(Number(window.zyraActiveGroupId||0));
     }catch(e){toast(e.message||'Não foi possível atualizar a capa.');}
     finally{button.disabled=false;button.textContent='📷 Alterar fotografia de capa';input.value='';}
   };
   box.append(button,hint,input);panel.insertBefore(box,panel.children[2]||null);
 }
 if(typeof originalOpen==='function')window.openZYRAGroup=async function(id){window.zyraActiveGroupId=Number(id);return originalOpen.apply(this,arguments)};
 const observer=new MutationObserver(()=>{const panel=document.querySelector('.zyra-group-admin');if(panel)addCoverEditor(panel)});
 observer.observe(document.body,{childList:true,subtree:true});
})();
</script></body></html>''', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.43</title>', HTML, count=1)


# ZYRA V5.23.44 — envio SMS robusto e acabamento da página de grupos.
HTML = HTML.replace('</body></html>', r'''<style id="zyra-v52344-groups-sms">
/* Grupos: capa ampla, informações legíveis e feed alinhado ao visual ZYRA. */
body.zyra-group-fullscreen #zyraGroupDetail{width:100%;max-width:900px;margin:0 auto!important;background:#100918!important}
body.zyra-group-fullscreen .zyra-group-cover{height:clamp(210px,34vh,320px)!important;background-size:cover!important;background-position:center!important}
body.zyra-group-fullscreen .zyra-group-head{padding:18px 17px 16px!important;background:linear-gradient(180deg,#1d102b,#130b1d)!important}
body.zyra-group-fullscreen .zyra-group-head h2{font-size:clamp(23px,6vw,30px)!important;line-height:1.15!important;margin:0 0 8px!important}
body.zyra-group-fullscreen .zyra-group-meta{font-size:13px!important;line-height:1.5!important;color:#cbb6da!important}
body.zyra-group-fullscreen .zyra-group-head>p{font-size:14px!important;line-height:1.5!important;margin:10px 0 13px!important;color:#f0e7f5!important}
body.zyra-group-fullscreen .zyra-group-actions{display:flex!important;gap:9px!important;flex-wrap:wrap!important;margin-top:13px!important}
body.zyra-group-fullscreen .zyra-group-tabs{display:flex!important;gap:7px!important;overflow-x:auto!important;padding:10px 12px!important;background:#130b1df5!important;border-bottom:1px solid #49235f!important;scrollbar-width:none!important}
body.zyra-group-fullscreen .zyra-group-tabs button{flex:0 0 auto!important;min-height:41px!important;border-radius:22px!important;padding:9px 15px!important;background:#291638!important;border:1px solid #4b2b60!important;color:#f0e5f7!important;font-weight:700!important}
body.zyra-group-fullscreen .zyra-group-tabs button.active{background:linear-gradient(100deg,#801bff,#e52ac5)!important;border-color:transparent!important;color:#fff!important}
body.zyra-group-fullscreen .zyra-group-composer,body.zyra-group-fullscreen .zyra-group-post,body.zyra-group-fullscreen .zyra-group-message{border-radius:18px!important;border:1px solid #4c2a61!important;background:linear-gradient(145deg,#1d102a,#130b1d)!important}
body.zyra-group-fullscreen .zyra-group-composer{margin:14px 12px!important;padding:13px!important}
body.zyra-group-fullscreen .zyra-group-post{margin:12px!important;padding:14px!important}
body.zyra-group-fullscreen .zyra-group-post p{white-space:pre-wrap!important;overflow-wrap:anywhere!important;line-height:1.5!important}
/* SMS: botão sempre clicável, visível e sem sobreposição da área de escrita. */
#messages.chat-open #chatThread .sendMessage{position:relative!important;z-index:30!important;pointer-events:auto!important}
#messages.chat-open #chatThread .sendMessage button{position:relative!important;z-index:31!important;pointer-events:auto!important;touch-action:manipulation!important}
#messages.chat-open #chatThread .sendMessage button.primary{display:grid!important;place-items:center!important;flex:0 0 46px!important;width:46px!important;min-width:46px!important;height:46px!important;border-radius:50%!important;opacity:1!important}
#messages.chat-open #chatThread .sendMessage button.primary:disabled{opacity:.55!important;cursor:wait!important}
</style>
<script id="zyra-v52344-sms-send-fix">
(function(){
  if(window.__zyraSmsSendFix52344)return;
  window.__zyraSmsSendFix52344=true;
  let sending=false;
  window.sendDirectMessage=async function(ev){
    if(ev){ev.preventDefault?.();ev.stopPropagation?.();}
    const input=document.getElementById('messageInput');
    const fileInput=document.getElementById('messageImage');
    const button=document.querySelector('#chatThread .sendMessage button.primary');
    const target=Number(window.activeChatId||0);
    if(sending)return;
    if(!target||!input){if(typeof toast==='function')toast('Abre primeiro uma conversa.');return;}
    const body=String(input.value||'').trim();
    const file=fileInput?.files?.[0]||null;
    if(!body&&!file){input.focus();return;}
    sending=true;
    input.disabled=true;
    if(button){button.disabled=true;button.dataset.oldText=button.textContent;button.textContent='…';}
    try{
      let image='';
      if(file){
        if(!file.type.startsWith('image/'))throw new Error('Escolhe uma fotografia válida.');
        image=await fileData(file);
      }
      const result=await socialRequest('/api/social/messages','POST',{user_id:target,text:body,image});
      if(result&&result.ok===false)throw new Error(result.error||'Não foi possível enviar a mensagem.');
      if(Number(window.activeChatId)===target){
        input.value='';
        if(fileInput)fileInput.value='';
        const preview=document.getElementById('messageImagePreview');
        if(preview)preview.textContent='';
      }
      if(typeof toast==='function')toast('Mensagem enviada.');
      /* A confirmação do envio não depende do refresh da conversa/lista. */
      try{if(typeof window.refreshMessages==='function'&&Number(window.activeChatId)===target)await window.refreshMessages(true);}catch(refreshError){console.warn('SMS enviado; atualização da conversa pendente:',refreshError);}
      try{if(typeof window.loadChats==='function')await window.loadChats();}catch(listError){console.warn('SMS enviado; atualização da lista pendente:',listError);}
      try{if(typeof window.refreshMessageBadge==='function')await window.refreshMessageBadge();}catch(badgeError){console.warn('Contador SMS:',badgeError);}
    }catch(error){
      console.error('Falha ao enviar SMS:',error);
      if(typeof toast==='function')toast(error?.message||'Não foi possível enviar a mensagem. Tenta novamente.');
    }finally{
      sending=false;
      input.disabled=false;
      if(button){button.disabled=false;button.textContent=button.dataset.oldText||'➤';delete button.dataset.oldText;}
      if(Number(window.activeChatId)===target)input.focus({preventScroll:true});
    }
  };
  const sendButton=document.querySelector('#chatThread .sendMessage button.primary');
  if(sendButton){sendButton.type='button';sendButton.onclick=window.sendDirectMessage;}
  const composer=document.getElementById('messageInput');
  if(composer){composer.addEventListener('keydown',function(event){if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();window.sendDirectMessage(event);}});}
})();
</script>\n</body></html>''', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.44</title>', HTML, count=1)


# ZYRA V5.23.45 — correção definitiva dos handlers de SMS e compositor de grupos.
# Mantém endpoints, permissões e esquema SQLite existentes.
HTML = HTML.replace('</body></html>', r"""
<style id="zyra-v52345-final-fixes">
/* Compositor de comunidade: uma única linha de ações, sem botão Publicar duplicado. */
body.zyra-group-fullscreen .zyra-group-composer{display:block!important}
body.zyra-group-fullscreen .zyra-group-composer>button[onclick^="publishGroupPost"]{display:none!important}
body.zyra-group-fullscreen .zyra-group-camera-row{display:flex!important;align-items:center!important;gap:10px!important}
body.zyra-group-fullscreen .zyra-group-composer textarea{display:block!important;width:100%!important;min-height:86px!important}
body.zyra-group-fullscreen .zyra-group-composer #groupPublishPhoto{flex:0 0 auto!important}
/* SMS: garante que o toque chega ao botão e que o compositor fica acima de sobreposições. */
#messages.chat-open #chatThread .sendMessage{position:relative!important;z-index:100!important;pointer-events:auto!important}
#messages.chat-open #chatThread .sendMessage>*{pointer-events:auto!important}
#messages.chat-open #chatThread .sendMessage button.primary{position:relative!important;z-index:101!important;pointer-events:auto!important;touch-action:manipulation!important}
</style>
<script id="zyra-v52345-final-fixes-js">
(function(){
  if(window.__zyra52345FinalFixes)return;
  window.__zyra52345FinalFixes=true;
  const $=id=>document.getElementById(id);
  let smsSending=false;
  function activeTarget(){
    let id=Number(window.activeChatId||0);
    if(!id){try{id=Number(activeChatId||0)}catch(_){}}
    return Number.isSafeInteger(id)&&id>0?id:0;
  }
  function cleanGroupComposer(){
    const root=$('zyraGroupTabContent');
    const composer=root?.querySelector('.zyra-group-composer');
    if(!composer)return;
    /* A versão antiga criava um botão Publicar e a versão da câmara criava outro. */
    composer.querySelectorAll('button[onclick^="publishGroupPost"]').forEach(b=>b.remove());
    const photoButton=$('groupPublishPhoto');
    if(photoButton){
      photoButton.type='button';
      photoButton.textContent='Publicar';
      /* Mantém o onclick original, que está ligado à função publishWithPhoto no seu escopo. */
    }
    const cameraRow=composer.querySelector('.zyra-group-camera-row');
    if(cameraRow){cameraRow.style.display='flex';}
  }
  const oldOpen=window.openZYRAGroup;
  if(typeof oldOpen==='function')window.openZYRAGroup=async function(){
    const result=await oldOpen.apply(this,arguments);
    requestAnimationFrame(cleanGroupComposer);
    setTimeout(cleanGroupComposer,180);
    return result;
  };
  const mo=new MutationObserver(()=>{if(document.body.classList.contains('zyra-group-fullscreen'))cleanGroupComposer()});
  mo.observe(document.body,{subtree:true,childList:true});

  window.sendDirectMessage=async function(ev){
    if(ev){ev.preventDefault?.();ev.stopPropagation?.();}
    if(smsSending)return;
    const target=activeTarget();
    const input=$('messageInput');
    const fileInput=$('messageImage');
    const button=document.querySelector('#chatThread .sendMessage button.primary');
    if(!target||!input){if(typeof toast==='function')toast('Abre primeiro uma conversa.');return;}
    const body=String(input.value||'').trim();
    const file=fileInput?.files?.[0]||null;
    if(!body&&!file){input.focus();return;}
    smsSending=true;
    if(button){button.disabled=true;button.dataset.zyraSending='1';}
    try{
      let image='';
      if(file){
        if(!file.type.startsWith('image/'))throw new Error('Escolhe uma fotografia válida.');
        if(file.size>6*1024*1024)throw new Error('A fotografia deve ter no máximo 6 MB.');
        image=await fileData(file);
      }
      const result=await socialRequest('/api/social/messages','POST',{user_id:target,text:body,image});
      if(!result||result.ok===false)throw new Error(result?.error||'O servidor não confirmou o envio.');
      if(activeTarget()===target){
        input.value='';
        if(fileInput)fileInput.value='';
        const preview=$('messageImagePreview');if(preview)preview.textContent='';
      }
      if(typeof toast==='function')toast('Mensagem enviada.');
      try{if(typeof window.refreshMessages==='function'&&activeTarget()===target)await window.refreshMessages(true);}catch(e){console.warn('Atualização SMS após envio:',e)}
      try{if(typeof window.loadChats==='function')await window.loadChats();}catch(e){console.warn('Atualização da lista SMS:',e)}
      try{if(typeof window.refreshMessageBadge==='function')await window.refreshMessageBadge();}catch(e){console.warn('Atualização do contador SMS:',e)}
    }catch(error){
      console.error('ZYRA SMS envio falhou:',error);
      if(typeof toast==='function')toast(error?.message||'Não foi possível enviar a mensagem.');
    }finally{
      smsSending=false;
      if(button){button.disabled=false;delete button.dataset.zyraSending;}
      if(input&&!input.disabled&&activeTarget()===target)input.focus({preventScroll:true});
    }
  };
  /* Captura o toque antes de handlers antigos ou inline que possam anular o envio. */
  document.addEventListener('click',function(ev){
    const button=ev.target.closest('#chatThread .sendMessage button.primary');
    if(!button)return;
    ev.preventDefault();ev.stopPropagation();ev.stopImmediatePropagation();
    window.sendDirectMessage(ev);
  },true);
  document.addEventListener('keydown',function(ev){
    if(ev.target?.id==='messageInput'&&ev.key==='Enter'&&!ev.shiftKey){
      ev.preventDefault();window.sendDirectMessage(ev);
    }
  },true);
  document.addEventListener('DOMContentLoaded',cleanGroupComposer);
  cleanGroupComposer();
})();
</script>
</body></html>""", 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.45</title>', HTML, count=1)


# V5.23.46 — navegação de grupos sem reparenting do painel.
HTML = HTML.replace('</body></html>', r"""<script id="zyra-group-stable-navigation-fix">
(function(){
  if(window.__zyraGroupStableNavigationFix)return;
  window.__zyraGroupStableNavigationFix=true;
  function decorate(){
    const panel=document.getElementById('zyraGroupDetail');
    if(!panel||!panel.querySelector('.zyra-group-cover'))return;
    if(!document.body.classList.contains('zyra-group-fullscreen'))document.body.classList.add('zyra-group-fullscreen');
    if(panel.querySelector('.zyra-group-appbar'))return;
    const title=panel.querySelector('.zyra-group-head h2')?.textContent?.trim()||'Comunidade ZYRA';
    const bar=document.createElement('div');bar.className='zyra-group-appbar';
    const back=document.createElement('button');back.type='button';back.setAttribute('aria-label','Voltar aos grupos');back.textContent='‹';
    back.addEventListener('click',()=>{if(typeof window.closeZYRAGroup==='function')window.closeZYRAGroup()});
    const name=document.createElement('div');name.className='zyra-group-appname';name.textContent=title;
    const sub=document.createElement('small');sub.textContent='Comunidade ZYRA';name.appendChild(sub);
    const search=document.createElement('button');search.type='button';search.setAttribute('aria-label','Pesquisar no grupo');search.textContent='⌕';
    search.addEventListener('click',()=>{const q=prompt('Pesquisar publicações neste grupo:');if(q===null)return;const term=q.trim().toLocaleLowerCase();panel.querySelectorAll('.zyra-group-post').forEach(card=>card.style.display=!term||card.textContent.toLocaleLowerCase().includes(term)?'':'none')});
    const more=document.createElement('button');more.type='button';more.setAttribute('aria-label','Opções do grupo');more.textContent='⋯';
    more.addEventListener('click',()=>{const admin=panel.querySelector('[data-zyra-admin]');if(admin)admin.click();else search.click()});
    bar.append(back,name,search,more);panel.insertBefore(bar,panel.firstChild);
  }
  const observer=new MutationObserver(()=>{if(document.body.classList.contains('zyra-group-fullscreen'))decorate()});
  observer.observe(document.body,{childList:true,subtree:true});
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',decorate,{once:true});else decorate();
})();
</script>""" + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.46</title>', HTML, count=1)

# Normaliza scripts adicionados por extensões antigas que foram guardados como raw strings Python.
def _zyra_normalize_legacy_script(match):
    attrs, body, closing = match.group(1), match.group(2), match.group(3)
    if body.startswith(r'\n'):
        body = body.replace(r'\n', '\n').replace(r"\'", "'")
    return attrs + body + closing
HTML = re.sub(r'(<script\b[^>]*>)(.*?)(</script>)', _zyra_normalize_legacy_script, HTML, flags=re.S | re.I)

# V5.23.48 — ligação definitiva do botão Mensagem do perfil público ao chat.
HTML = HTML.replace('</body></html>', r"""<script id="zyra-profile-message-click-v52348">
(function(){
  if(window.__zyraProfileMessageClick52348)return;
  window.__zyraProfileMessageClick52348=true;
  const getTarget=()=>Number(window.zyraViewedProfileId||window.zyraLastViewedProfileId||window.zyraLastViewedProfile?.id||0);
  function bindMessageButton(target){
    const actions=document.getElementById('publicActions');
    if(!actions||!target)return;
    const old=[...actions.querySelectorAll('button')].find(b=>/mensagem|sms/i.test((b.innerText||b.textContent||'').trim()));
    if(!old)return;
    const button=old.cloneNode(true);
    button.type='button';
    button.disabled=false;
    button.removeAttribute('disabled');
    button.onclick=async function(ev){
      ev.preventDefault();ev.stopPropagation();
      const id=Number(target);
      if(!Number.isSafeInteger(id)||id<=0){if(typeof window.toast==='function')window.toast('Não foi possível identificar este perfil.');return;}
      if(typeof window.openChat!=='function'){if(typeof window.toast==='function')window.toast('A função de mensagens não está disponível.');return;}
      try{await window.openChat(id,document.getElementById('publicName')?.textContent||'Conversa');}
      catch(error){if(typeof window.toast==='function')window.toast(error?.message||'Não foi possível abrir a conversa.');}
    };
    old.replaceWith(button);
  }
  const previous=window.viewUserProfile;
  if(typeof previous==='function'){
    window.viewUserProfile=async function(id){
      const target=Number(id||0);
      window.zyraViewedProfileId=target;
      const result=await previous.apply(this,arguments);
      bindMessageButton(target||getTarget());
      return result;
    };
  }
  document.addEventListener('click',function(ev){
    const button=ev.target?.closest?.('#publicActions button');
    if(!button||!/mensagem|sms/i.test((button.innerText||button.textContent||'').trim()))return;
    if(button.dataset.zyraMessageBound==='52348')return;
    const target=getTarget();
    if(!target)return;
    button.dataset.zyraMessageBound='52348';
    button.onclick=async function(e){
      e.preventDefault();e.stopPropagation();
      if(typeof window.openChat==='function')await window.openChat(target,document.getElementById('publicName')?.textContent||'Conversa');
      else if(typeof window.toast==='function')window.toast('A função de mensagens não está disponível.');
    };
  },true);
})();
</script>""" + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.48</title>', HTML, count=1)


# ZYRA V5.23.49 — recuperação do clique Mensagem no perfil público.
# Reutiliza a função de conversa existente; delegação mantém o clique após recriações do DOM.
_ZYRA_PROFILE_MESSAGE_CLICK_FIX = r"""
<script id="zyra-profile-message-click-fix-v52349">
(function(){
  if (window.__zyraProfileMessageClickFix52349) return;
  window.__zyraProfileMessageClickFix52349 = true;

  function getTarget(){
    const candidates = [
      window.zyraViewedProfileId,
      window.zyraLastViewedProfileId,
      window.zyraLastViewedProfile && window.zyraLastViewedProfile.id
    ];
    for (const value of candidates) {
      const id = Number(value || 0);
      if (Number.isSafeInteger(id) && id > 0) return id;
    }
    return 0;
  }

  document.addEventListener("click", async function(event){
    const button = event.target && event.target.closest
      ? event.target.closest("#publicActions button")
      : null;
    if (!button) return;

    const label = (button.textContent || "").trim();
    const isMessageButton =
      button.classList.contains("zyra-reference-message-btn") ||
      button.classList.contains("zyra-profile-sms") ||
      /^(✉\\s*)?mensagem$/i.test(label) ||
      /enviar\\s+sms/i.test(label);

    if (!isMessageButton) return;

    event.preventDefault();
    event.stopPropagation();
    if (typeof event.stopImmediatePropagation === "function") event.stopImmediatePropagation();

    const target = getTarget();
    if (!target) {
      if (typeof window.toast === "function") window.toast("Não foi possível identificar este perfil. Fecha e abre o perfil novamente.");
      return;
    }
    if (typeof window.openChat !== "function") {
      if (typeof window.toast === "function") window.toast("A função de mensagens não está disponível.");
      return;
    }

    const name = (document.getElementById("publicName")?.textContent || "Conversa").trim();
    try {
      await window.openChat(target, name);
    } catch (error) {
      if (typeof window.toast === "function") window.toast(error?.message || "Não foi possível abrir esta conversa.");
    }
  }, true);
})();
</script>
"""
if "</body></html>" in HTML:
    HTML = HTML.replace("</body></html>", _ZYRA_PROFILE_MESSAGE_CLICK_FIX + "</body></html>", 1)
else:
    raise RuntimeError("Não foi encontrado o fecho do HTML para aplicar a correção.")
HTML = re.sub(r"<title>.*?</title>", "<title>ZYRA — V5.23.49</title>", HTML, count=1, flags=re.I)


# ZYRA V5.23.51 — Criar Página nas Definições; perfil público preservado.
# Não altera o botão Seguir nem o botão Mensagem do perfil público.
_ZYRA_SETTINGS_CREATE_PAGE_V52351 = r"""
<script id="zyra-settings-create-page-v52351">
(function(){
  if (window.__zyraSettingsCreatePage52351) return;
  window.__zyraSettingsCreatePage52351 = true;

  function addCreatePageToSettings(){
    const settings = document.getElementById('settings');
    const grid = settings && settings.querySelector('.account-tools-grid');
    if (!grid || grid.querySelector('.zyra-create-page-setting')) return;

    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'account-tool zyra-create-page-setting';
    button.innerHTML = '<span class="tool-icon" aria-hidden="true">▣</span><b>Criar Página</b><small>Cria uma Página para a tua marca, projeto ou comunidade</small>';
    button.addEventListener('click', function(){
      if (typeof window.go === 'function') window.go('pages');
      window.setTimeout(function(){
        if (typeof window.createZYRAPage530 === 'function') {
          window.createZYRAPage530();
        } else if (typeof window.toast === 'function') {
          window.toast('A área de Páginas ainda não está disponível.');
        }
      }, 180);
    });
    grid.appendChild(button);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', addCreatePageToSettings, {once:true});
  } else {
    addCreatePageToSettings();
  }
  const observer = new MutationObserver(addCreatePageToSettings);
  observer.observe(document.body, {childList:true, subtree:true});
})();
</script>
"""
if "</body></html>" not in HTML:
    raise RuntimeError("Não foi encontrado o fim do HTML da ZYRA.")
HTML = HTML.replace("</body></html>", _ZYRA_SETTINGS_CREATE_PAGE_V52351 + "</body></html>", 1)
HTML = re.sub(r"<title>.*?</title>", "<title>ZYRA — V5.23.52</title>", HTML, count=1, flags=re.I)


# ZYRA V5.23.52 — Páginas avançadas: pesquisa, detalhes e edição administrativa.
_ZYRA_V52352_GET = ZYRAHandler.do_GET
def _zyra_v52352_get(self):
    from urllib.parse import urlparse, parse_qs
    parsed=urlparse(self.path); route=parsed.path; params=parse_qs(parsed.query)
    if route == '/api/social/pages' and self.current_user():
        user=self.current_user()
        term=(params.get('q',[''])[0] or '').strip().lower()
        with connect_db() as db:
            rows=db.execute("""SELECT p.*,
                (SELECT COUNT(*) FROM zyra_page_follows f WHERE f.page_id=p.id) followers,
                EXISTS(SELECT 1 FROM zyra_page_follows f WHERE f.page_id=p.id AND f.user_id=?) following,
                EXISTS(SELECT 1 FROM zyra_page_members m WHERE m.page_id=p.id AND m.user_id=?) is_admin,
                (SELECT COUNT(*) FROM zyra_page_loops l WHERE l.page_id=p.id) loops
                FROM zyra_pages p
                WHERE (p.privacy='public' OR p.owner_id=? OR EXISTS(SELECT 1 FROM zyra_page_members m WHERE m.page_id=p.id AND m.user_id=?))
                AND (?='' OR lower(p.name||' '||p.category||' '||p.description) LIKE ?)
                ORDER BY followers DESC,p.created_at DESC LIMIT 100""",
                (user['id'],user['id'],user['id'],user['id'],term,'%'+term+'%')).fetchall()
            self.send_json(200,{'pages':[dict(x) for x in rows]}); return
    return _ZYRA_V52352_GET(self)
ZYRAHandler.do_GET=_zyra_v52352_get

_ZYRA_V52352_POST = ZYRAHandler.do_POST
def _zyra_v52352_post(self):
    if self.path in ('/api/social/pages/create','/api/social/pages/update'):
        user=self.current_user()
        if not user: self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        try: payload=self.read_json()
        except Exception as e: self.send_json(400,{'error':str(e)}); return
        with connect_db() as db:
            if self.path.endswith('/create'):
                name=str(payload.get('name','')).strip()[:80]
                category=str(payload.get('category','')).strip()[:50]
                description=str(payload.get('description','')).strip()[:500]
                avatar=str(payload.get('avatar',''))[:7500000]
                cover=str(payload.get('cover',''))[:3000000]
                privacy=str(payload.get('privacy','public'))
                handle=str(payload.get('handle','')).strip().lstrip('@')[:40]
                website=str(payload.get('website','')).strip()[:200]
                contact=str(payload.get('contact','')).strip()[:120]
                location=str(payload.get('location','')).strip()[:120]
                action_label=str(payload.get('action_label','')).strip()[:40]
                action_url=str(payload.get('action_url','')).strip()[:250]
                if len(name)<3 or not category: self.send_json(400,{'error':'Indica um nome (mínimo 3 caracteres) e uma categoria.'}); return
                if privacy not in ('public','private'): privacy='public'
                for value,allowed in ((avatar,('image/jpeg','image/png','image/webp')),(cover,('image/jpeg','image/png','image/webp'))):
                    if value and not any(value.startswith('data:'+m+';base64,') for m in allowed): self.send_json(400,{'error':'Usa imagens JPG, PNG ou WebP.'}); return
                cur=db.execute('INSERT INTO zyra_pages(name,category,description,avatar,cover,owner_id,privacy,created_at,handle,website,contact,location,action_label,action_url) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(name,category,description,avatar,cover,user['id'],privacy,time.time(),handle,website,contact,location,action_label,action_url))
                db.execute('INSERT INTO zyra_page_members(page_id,user_id,role,joined_at) VALUES(?,?,?,?)',(cur.lastrowid,user['id'],'admin',time.time()))
                self.send_json(201,{'ok':True,'page_id':cur.lastrowid}); return
            pid=int(payload.get('page_id',0)); member=db.execute("SELECT role FROM zyra_page_members WHERE page_id=? AND user_id=?",(pid,user['id'])).fetchone()
            if not member or member['role'] not in ('admin','editor'):
                self.send_json(403,{'error':'Só administradores ou editores podem editar esta Página.'}); return
            fields={'name':str(payload.get('name','')).strip()[:80], 'category':str(payload.get('category','')).strip()[:50], 'description':str(payload.get('description','')).strip()[:500], 'avatar':str(payload.get('avatar',''))[:7500000], 'cover':str(payload.get('cover',''))[:3000000], 'privacy':str(payload.get('privacy','public')), 'handle':str(payload.get('handle','')).strip().lstrip('@')[:40], 'website':str(payload.get('website','')).strip()[:200], 'contact':str(payload.get('contact','')).strip()[:120], 'location':str(payload.get('location','')).strip()[:120], 'action_label':str(payload.get('action_label','')).strip()[:40], 'action_url':str(payload.get('action_url','')).strip()[:250]}
            if len(fields['name'])<3 or not fields['category']: self.send_json(400,{'error':'Nome e categoria são obrigatórios.'}); return
            if fields['privacy'] not in ('public','private'): fields['privacy']='public'
            for key,mimes in (('avatar',('image/jpeg','image/png','image/webp')),('cover',('image/jpeg','image/png','image/webp'))):
                if fields[key] and not any(fields[key].startswith('data:'+m+';base64,') for m in mimes): self.send_json(400,{'error':'Usa imagens JPG, PNG ou WebP.'}); return
            db.execute('UPDATE zyra_pages SET name=?,category=?,description=?,avatar=?,cover=?,privacy=?,handle=?,website=?,contact=?,location=?,action_label=?,action_url=? WHERE id=?',(fields['name'],fields['category'],fields['description'],fields['avatar'],fields['cover'],fields['privacy'],fields['handle'],fields['website'],fields['contact'],fields['location'],fields['action_label'],fields['action_url'],pid))
            self.send_json(200,{'ok':True}); return
    return _ZYRA_V52352_POST(self)
ZYRAHandler.do_POST=_zyra_v52352_post

_ZYRA_V52352_UI = r"""<style id="zyra-pages-advanced-style-v52352">
.zyra-pages-heading{display:flex;align-items:center;justify-content:space-between;gap:10px}.zyra-page-tabs,.zyra-search-tabs{display:flex;gap:7px;overflow-x:auto;padding:8px 0 12px;scrollbar-width:none}.zyra-page-tabs button,.zyra-search-tabs button{white-space:nowrap;border:1px solid #513064;background:#21132e;color:#e8d7f4;border-radius:22px;padding:9px 14px;font-weight:700}.zyra-page-tabs button.active,.zyra-search-tabs button.active{background:linear-gradient(100deg,#801bff,#e52ac5);border-color:transparent;color:white}.zyra-page-result{display:flex;align-items:center;gap:12px;padding:12px 4px;border-bottom:1px solid #392347}.zyra-page-result:last-child{border:0}.zyra-page-avatar{width:58px;height:58px;flex:0 0 58px;border-radius:16px;display:grid;place-items:center;background:linear-gradient(135deg,#801bff,#e52ac5);font-weight:900;font-size:22px;overflow:hidden}.zyra-page-avatar img{width:100%;height:100%;object-fit:cover}.zyra-page-result-main{flex:1;min-width:0}.zyra-page-result-main b{display:block;overflow-wrap:anywhere}.zyra-page-cover{height:170px;border-radius:18px 18px 0 0;background:linear-gradient(120deg,#35104d,#8b20ff,#ed35c7);background-size:cover;background-position:center}.zyra-page-identity{display:flex;align-items:end;gap:12px;padding:0 13px;margin-top:-36px;position:relative}.zyra-page-identity .zyra-page-avatar{width:86px;height:86px;flex-basis:86px;border:4px solid #180e23;border-radius:22px}.zyra-page-identity h2{margin:0 0 6px;font-size:23px;overflow-wrap:anywhere}.zyra-page-actions{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}.zyra-page-actions button{border:1px solid #59346d;background:#291638;border-radius:13px;padding:10px 13px}.zyra-page-actions .primary{background:linear-gradient(100deg,#801bff,#e52ac5);border:0}.zyra-page-statgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.zyra-page-stat{background:#241432;border:1px solid #49305b;border-radius:13px;padding:12px;text-align:center}.zyra-page-stat b{display:block;font-size:20px}.zyra-page-stat small{color:#c4afd4}.zyra-page-form-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.zyra-page-form-grid .wide{grid-column:1/-1}.zyra-page-file{font-size:12px;color:#cdb8dd}.zyra-search-result-section{margin:12px 0}.zyra-search-result-section h3{font-size:16px;color:#e6c4ff}
</style>
<script id="zyra-pages-advanced-v52352">
(function(){
 if(window.__zyraPagesAdvanced52352)return;window.__zyraPagesAdvanced52352=true;
 const $=id=>document.getElementById(id), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 let activePage=null,searchKind='all';
 function avatar(p){return p.avatar?`<img src="${p.avatar}" alt="">`:esc((p.name||'P').slice(0,1).toUpperCase())}
 window.openZYRAPageCreateForm=function(){
  let box=$('zyraPageCreateModal52352');if(!box){box=document.createElement('div');box.id='zyraPageCreateModal52352';box.className='modalback';box.innerHTML=`<div class="modal"><h2>Criar Página ZYRA</h2><p class="small">Preenche as informações para apresentar a tua marca, projeto ou comunidade.</p><input id="zPageName52352" class="field" maxlength="80" placeholder="Nome da Página *"><select id="zPageCategory52352" class="field"><option value="">Escolher categoria *</option><option>Entretenimento</option><option>Criador de conteúdo digital</option><option>Negócio</option><option>Educação</option><option>Comunidade</option><option>Desporto</option><option>Música</option><option>Tecnologia</option><option>Outra</option></select><textarea id="zPageDesc52352" class="field" maxlength="500" placeholder="Descrição da Página"></textarea><input id="zPageHandle52352" class="field" maxlength="40" placeholder="Nome de utilizador (@nome) — opcional"><input id="zPageWebsite52352" class="field" maxlength="200" placeholder="Website ou ligação — opcional"><input id="zPageContact52352" class="field" maxlength="120" placeholder="Contacto — opcional"><input id="zPageLocation52352" class="field" maxlength="120" placeholder="Localização — opcional"><input id="zPageActionLabel52352" class="field" maxlength="40" placeholder="Botão de ação (ex.: Contactar) — opcional"><input id="zPageActionUrl52352" class="field" maxlength="250" placeholder="Ligação do botão de ação — opcional"><div class="zyra-page-form-grid"><label class="zyra-page-file">Fotografia de perfil<input id="zPageAvatar52352" type="file" accept="image/png,image/jpeg,image/webp"></label><label class="zyra-page-file">Fotografia de capa<input id="zPageCover52352" type="file" accept="image/png,image/jpeg,image/webp"></label><label class="wide small">Visibilidade<select id="zPagePrivacy52352" class="field"><option value="public">Página pública</option><option value="private">Página privada</option></select></label></div><div class="modalactions"><button onclick="document.getElementById('zyraPageCreateModal52352').classList.remove('show')">Cancelar</button><button class="primary" onclick="submitZYRAPageCreate52352()">Criar Página</button></div></div>`;document.body.appendChild(box)}box.classList.add('show');
 };
 async function readImage(id,max){const f=$(id)?.files?.[0];if(!f)return '';if(!['image/jpeg','image/png','image/webp'].includes(f.type)||f.size>max)throw Error('Imagem inválida ou demasiado grande. Usa JPG, PNG ou WebP.');return await new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(r.result);r.onerror=()=>no(Error('Não foi possível ler a imagem.'));r.readAsDataURL(f)})}
 window.submitZYRAPageCreate52352=async function(){const name=$('zPageName52352')?.value.trim(),category=$('zPageCategory52352')?.value;if(!name||name.length<3||!category){toast('Indica o nome e a categoria da Página.');return}try{const avatarData=await readImage('zPageAvatar52352',5*1024*1024),coverData=await readImage('zPageCover52352',2*1024*1024);const r=await socialRequest('/api/social/pages/create','POST',{name,category,description:$('zPageDesc52352').value,handle:$('zPageHandle52352').value,website:$('zPageWebsite52352').value,contact:$('zPageContact52352').value,location:$('zPageLocation52352').value,action_label:$('zPageActionLabel52352').value,action_url:$('zPageActionUrl52352').value,avatar:avatarData,cover:coverData,privacy:$('zPagePrivacy52352').value});$('zyraPageCreateModal52352').classList.remove('show');toast('Página criada com sucesso.');await loadZYRAPages530();if(r.page_id)openZYRAPageAdvanced52352(r.page_id)}catch(e){toast(e.message||'Não foi possível criar a Página.')}};
 window.openZYRAPageAdvanced52352=async function(id){try{const r=await socialRequest('/api/social/pages');const p=(r.pages||[]).find(x=>Number(x.id)===Number(id));if(!p){toast('Página não encontrada.');return}activePage=p;$('zyraPagesDirectory530').hidden=true;const d=$('zyraPageDetail530');d.hidden=false;d.innerHTML=`<button class="miniAction" onclick="closeZYRAPageAdvanced52352()">‹ Voltar às Páginas</button><div class="card" style="padding:0;overflow:hidden"><div class="zyra-page-cover" style="${p.cover?`background-image:url('${p.cover}')`:''}"></div><div class="zyra-page-identity"><span class="zyra-page-avatar">${avatar(p)}</span><div><h2>${esc(p.name)}</h2><small class="small">${esc(p.category)} · ${Number(p.followers||0)} seguidores</small></div></div><div style="padding:13px"><p>${esc(p.description||'Esta Página ainda não adicionou uma descrição.')}</p><div class="small">${p.handle?'@'+esc(p.handle)+' · ':''}${p.location?esc(p.location)+' · ':''}${p.website?`<a href="${esc(p.website)}" target="_blank" rel="noopener">Website</a>`:''}${p.contact?' · '+esc(p.contact):''}</div>${p.action_label&&p.action_url?`<p><a class="primary" href="${esc(p.action_url)}" target="_blank" rel="noopener">${esc(p.action_label)}</a></p>`:''}<div class="zyra-page-actions">${p.is_admin?'<button class="primary" onclick="editZYRAPage52352()">✎ Editar Página</button><button onclick="openZYRAPageStudio52352()">▥ Studio</button><button onclick="openZYRAPageSettings52352()">⚙ Definições</button>':`<button class="primary" onclick="followZYRAPage530(${Number(p.id)},${!p.following})">${p.following?'A seguir':'＋ Seguir Página'}</button>`}<button onclick="copyZYRAPageLink52352(${Number(p.id)})">↗ Copiar link</button></div><div class="zyra-page-statgrid"><div class="zyra-page-stat"><b>${Number(p.followers||0)}</b><small>Seguidores</small></div><div class="zyra-page-stat"><b>${Number(p.loops||0)}</b><small>Loops</small></div><div class="zyra-page-stat"><b>${p.is_admin?'Admin':'Pública'}</b><small>Gestão</small></div></div></div></div><div class="zyra-page-tabs"><button class="active">Publicações</button><button onclick="toast('Galeria de fotos da Página')">Fotos</button><button onclick="toast('Loops publicados pela Página')">Loops</button><button onclick="toast('Informações da Página')">Sobre</button></div><div class="card"><h3>Publicações da Página</h3><div class="empty">As publicações desta Página aparecerão aqui.</div></div>`;window.scrollTo({top:0,behavior:'smooth'})}catch(e){toast(e.message||'Não foi possível abrir a Página.')}};
 window.closeZYRAPageAdvanced52352=function(){$('zyraPageDetail530').hidden=true;$('zyraPagesDirectory530').hidden=false;activePage=null;loadZYRAPages530()};
 window.editZYRAPage52352=async function(){if(!activePage)return;const p=activePage;let name=prompt('Nome da Página',p.name);if(name===null)return;let category=prompt('Categoria',p.category);if(category===null)return;let description=prompt('Descrição',p.description||'');if(description===null)return;try{await socialRequest('/api/social/pages/update','POST',{page_id:p.id,name,category,description,avatar:p.avatar||'',cover:p.cover||'',privacy:p.privacy||'public',handle:p.handle||'',website:p.website||'',contact:p.contact||'',location:p.location||'',action_label:p.action_label||'',action_url:p.action_url||''});toast('Página atualizada.');openZYRAPageAdvanced52352(p.id);loadZYRAPages530()}catch(e){toast(e.message)}};
 window.createZYRAPage530=window.openZYRAPageCreateForm;
 window.openZYRAPageStudio52352=function(){if(!activePage)return;const p=activePage;const d=$('zyraPageDetail530');const old=d.querySelector('.zyra-page-studio');if(old){old.remove();return}const panel=document.createElement('div');panel.className='card zyra-page-studio';panel.innerHTML=`<h3>Studio da Página</h3><div class="zyra-page-statgrid"><div class="zyra-page-stat"><b>${Number(p.followers||0)}</b><small>Seguidores</small></div><div class="zyra-page-stat"><b>${Number(p.loops||0)}</b><small>Loops publicados</small></div><div class="zyra-page-stat"><b>${p.is_admin?'Ativa':'Pública'}</b><small>Estado</small></div></div><p class="small">As estatísticas são calculadas a partir da atividade disponível nesta versão.</p>`;d.appendChild(panel)};
 window.openZYRAPageSettings52352=function(){if(activePage)editZYRAPage52352()};
 window.copyZYRAPageLink52352=async function(id){const url=location.origin+location.pathname+'?page='+id;try{await navigator.clipboard.writeText(url);toast('Link copiado.')}catch(e){prompt('Copia o link da Página:',url)}};
 const oldLoad=window.loadZYRAPages530;window.loadZYRAPages530=async function(){await oldLoad();const box=$('zyraPagesList530');if(!box)return;try{const r=await socialRequest('/api/social/pages');box.innerHTML=(r.pages||[]).map(p=>`<div class="zyra-page-result" data-search="${esc((p.name+' '+p.category+' '+p.description).toLowerCase())}"><span class="zyra-page-avatar">${avatar(p)}</span><span class="zyra-page-result-main"><b>${esc(p.name)}</b><small class="small">${esc(p.category)} · ${Number(p.followers||0)} seguidores</small></span><button class="miniAction" onclick="openZYRAPageAdvanced52352(${Number(p.id)})">Ver Página</button></div>`).join('')||'<div class="empty">Ainda não existem Páginas. Cria a primeira!</div>';const mine=$('zyraMyPages530');if(mine)mine.innerHTML=(r.pages||[]).filter(p=>p.is_admin).map(p=>`<button class="rowline" style="width:100%;background:none;color:inherit;text-align:left" onclick="openZYRAPageAdvanced52352(${Number(p.id)})"><b>${esc(p.name)}</b><span class="small">${Number(p.followers||0)} seguidores</span></button>`).join('')||'Ainda não administras nenhuma Página.'}catch(e){box.textContent=e.message}};
 // Search screen gains Facebook-like category filters; results remain inside ZYRA's existing search.
 const search=$('search');if(search&&!$('zyraSearchTabs52352')){const tabs=document.createElement('nav');tabs.id='zyraSearchTabs52352';tabs.className='zyra-search-tabs';tabs.innerHTML=['Tudo','Posts','Pessoas','Reels','Grupos','Páginas'].map((x,i)=>`<button type="button" data-kind="${['all','posts','people','reels','groups','pages'][i]}" class="${i===0?'active':''}">${x}</button>`).join('');$('searchInput').insertAdjacentElement('afterend',tabs);tabs.addEventListener('click',ev=>{const b=ev.target.closest('button[data-kind]');if(!b)return;searchKind=b.dataset.kind;tabs.querySelectorAll('button').forEach(x=>x.classList.toggle('active',x===b));window.searchAll()})}
 const oldSearch=window.searchAll;window.searchAll=async function(){const input=$('searchInput'),out=$('searchResults'),q=(input?.value||'').trim();if(!q){out.className='empty';out.textContent='Pesquisa pessoas, publicações, grupos e Páginas da comunidade ZYRA.';return}out.className='';out.innerHTML='<div class="empty">A pesquisar…</div>';try{let html='';if(searchKind==='all'||searchKind==='pages'){const r=await socialRequest('/api/social/pages?q='+encodeURIComponent(q));const pages=r.pages||[];if(pages.length)html+='<section class="zyra-search-result-section"><h3>Páginas</h3>'+pages.map(p=>`<button class="zyra-page-result" style="width:100%;background:none;color:inherit;text-align:left" onclick="go(\'pages\');openZYRAPageAdvanced52352(${Number(p.id)})"><span class="zyra-page-avatar">${avatar(p)}</span><span class="zyra-page-result-main"><b>${esc(p.name)}</b><small class="small">${esc(p.category)} · ${Number(p.followers||0)} seguidores</small></span><span>›</span></button>`).join('')+'</section>'}
 if(searchKind==='all'||searchKind==='people'){const r=await socialRequest('/api/social/users?q='+encodeURIComponent(q));if((r.users||[]).length)html+='<section class="zyra-search-result-section"><h3>Pessoas</h3>'+r.users.map(u=>`<div class="rowline"><button class="avatar" onclick="viewUserProfile(${Number(u.id)})">${u.avatar?`<img src="${u.avatar}" alt="">`:esc((u.name||'Z').slice(0,1).toUpperCase())}</button><span style="flex:1"><b>${esc(u.name)}</b><small class="small" style="display:block">Perfil ZYRA</small></span><button class="miniAction" onclick="viewUserProfile(${Number(u.id)})">Ver perfil</button></div>`).join('')+'</section>'}
 if(searchKind==='all'||searchKind==='posts'){const f=await socialRequest('/api/social/feed');const posts=(f.posts||[]).filter(p=>((p.text||'')+' '+(p.name||'')).toLowerCase().includes(q.toLowerCase()));if(posts.length)html+='<section class="zyra-search-result-section"><h3>Publicações</h3>'+posts.map(socialPostCard).join('')+'</section>'}
 if(searchKind==='reels'){const r=await socialRequest('/api/social/loops/feed');const loops=(r.loops||[]).filter(x=>((x.caption||'')+' '+(x.name||x.page_name||'')).toLowerCase().includes(q.toLowerCase()));if(loops.length)html+='<section class="zyra-search-result-section"><h3>Reels / Loops</h3>'+loops.map(x=>`<div class="card"><b>${esc(x.name||x.page_name||'ZYRA Loop')}</b><p>${esc(x.caption||'')}</p><small class="small">Vídeo da comunidade ZYRA</small></div>`).join('')+'</section>'}
 if(searchKind==='groups'){const r=await socialRequest('/api/social/groups');const groups=(r.groups||[]).filter(g=>((g.name||'')+' '+(g.description||'')).toLowerCase().includes(q.toLowerCase()));if(groups.length)html+='<section class="zyra-search-result-section"><h3>Grupos</h3>'+groups.map(g=>`<div class="rowline"><span style="flex:1"><b>${esc(g.name)}</b><small class="small" style="display:block">${Number(g.members||0)} membros · ${g.privacy==='private'?'Privado':'Público'}</small></span><button class="miniAction" onclick="go('groups')">Ver grupo</button></div>`).join('')+'</section>'}
 out.innerHTML=html||'<div class="empty">Nenhum resultado encontrado.</div>';
 }catch(e){out.innerHTML=`<div class="empty">${esc(e.message||'Erro na pesquisa.')}</div>`}};
 document.addEventListener('DOMContentLoaded',()=>{if($('pages')?.classList.contains('active'))loadZYRAPages530()});
})();
</script>
"""
HTML = HTML.replace("</body></html>", _ZYRA_V52352_UI + "</body></html>", 1)

# Migração compatível: acrescenta campos avançados sem apagar Páginas existentes.
_ZYRA_V52352_INIT_DB = init_db
def init_db():
    _ZYRA_V52352_INIT_DB()
    with connect_db() as db:
        cols={r['name'] for r in db.execute("PRAGMA table_info(zyra_pages)").fetchall()}
        for name,definition in (('handle',"TEXT NOT NULL DEFAULT ''"),('website',"TEXT NOT NULL DEFAULT ''"),('contact',"TEXT NOT NULL DEFAULT ''"),('location',"TEXT NOT NULL DEFAULT ''"),('action_label',"TEXT NOT NULL DEFAULT ''"),('action_url',"TEXT NOT NULL DEFAULT ''")):
            if name not in cols: db.execute(f'ALTER TABLE zyra_pages ADD COLUMN {name} {definition}')


# ZYRA V5.23.53 — Perfil de Páginas reorganizado conforme à referência.
# Esta atualização é aditiva: mantém os endpoints, tabelas, autenticação e dados existentes.
_ZYRA_V52353_GET = ZYRAHandler.do_GET
def _zyra_v52353_get(self):
    from urllib.parse import urlparse, parse_qs
    parsed = urlparse(self.path)
    if parsed.path == '/api/social/pages/loops':
        user = self.current_user()
        if not user:
            self.send_json(401, {'error': 'Inicia sessão para continuar.'})
            return
        try:
            page_id = int(parse_qs(parsed.query).get('page_id', ['0'])[0])
        except (TypeError, ValueError):
            self.send_json(400, {'error': 'Página inválida.'})
            return
        with connect_db() as db:
            page = db.execute(
                """SELECT p.id,p.privacy,p.owner_id,
                   EXISTS(SELECT 1 FROM zyra_page_members m
                          WHERE m.page_id=p.id AND m.user_id=?) is_admin
                   FROM zyra_pages p WHERE p.id=?""",
                (user['id'], page_id)
            ).fetchone()
            if not page:
                self.send_json(404, {'error': 'Página não encontrada.'})
                return
            if page['privacy'] != 'public' and page['owner_id'] != user['id'] and not page['is_admin']:
                self.send_json(403, {'error': 'Esta Página é privada.'})
                return
            rows = db.execute(
                """SELECT l.id,l.page_id,l.caption,l.video_data,l.mime_type,l.created_at,
                          p.name AS page_name,p.avatar AS page_avatar
                   FROM zyra_page_loops l JOIN zyra_pages p ON p.id=l.page_id
                   WHERE l.page_id=? ORDER BY l.created_at DESC LIMIT 100""",
                (page_id,)
            ).fetchall()
            self.send_json(200, {'loops': [dict(row) for row in rows]})
            return
    return _ZYRA_V52353_GET(self)
ZYRAHandler.do_GET = _zyra_v52353_get

_ZYRA_V52353_UI = r"""<style id="zyra-pages-profile-v52353">
.zyra-page-profile{overflow:hidden;padding:0!important}
.zyra-page-profile-cover{height:clamp(155px,38vw,245px);background:linear-gradient(120deg,#35104d,#8b20ff,#ed35c7);background-size:cover;background-position:center;position:relative}
.zyra-page-profile-identity{display:flex;align-items:flex-end;gap:13px;padding:0 15px;margin-top:-43px;position:relative;z-index:2}
.zyra-page-profile-avatar{width:108px;height:108px;flex:0 0 108px;border-radius:50%;overflow:hidden;border:5px solid #180e23;background:linear-gradient(135deg,#801bff,#e52ac5);display:grid;place-items:center;font-size:34px;font-weight:900;box-shadow:0 5px 20px #0008}
.zyra-page-profile-avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}
.zyra-page-profile-title{min-width:0;padding:0 0 8px}
.zyra-page-profile-title h2{font-size:clamp(22px,6vw,31px);line-height:1.12;margin:0 0 7px;overflow-wrap:anywhere}
.zyra-page-profile-meta{display:flex;gap:14px;flex-wrap:wrap;color:#d7c1e8;font-size:13px}
.zyra-page-verified{display:inline-grid;place-items:center;width:21px;height:21px;border-radius:50%;background:#1687f8;color:white;font-size:13px;vertical-align:3px;margin-left:4px}
.zyra-page-profile-actions{display:grid;grid-template-columns:1.25fr 1fr 48px;gap:8px;padding:14px 14px 16px}
.zyra-page-profile-actions button{min-width:0;border:1px solid #63327d;border-radius:15px;padding:12px 8px;background:#21132e;color:#fff;font-weight:700}
.zyra-page-profile-actions .zyra-page-follow{background:linear-gradient(100deg,#801bff,#e52ac5);border:0;font-size:14px}
.zyra-page-profile-actions .zyra-page-share{font-weight:650}
.zyra-page-profile-actions .zyra-page-menu{font-size:22px;padding:6px}
.zyra-page-menu-panel[hidden]{display:none}.zyra-page-menu-panel{margin:0 14px 13px;padding:8px;background:#21132e;border:1px solid #58316e;border-radius:15px;display:grid;gap:5px}
.zyra-page-menu-panel button{background:transparent;border:0;color:#fff;text-align:left;padding:11px;border-radius:10px}
.zyra-page-menu-panel button:active{background:#47205e}
.zyra-page-info{margin:0 14px 14px;padding:14px;background:linear-gradient(145deg,#21132e,#160d20);border:1px solid #4c2b61;border-radius:17px}
.zyra-page-info h3{font-size:16px;margin:0 0 10px;color:#e9caff}
.zyra-page-info-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.zyra-page-info-item{min-width:0}
.zyra-page-info-item b{display:block;color:#c6a6da;font-size:11px;margin-bottom:3px}
.zyra-page-info-item span,.zyra-page-info-item a{display:block;font-size:13px;overflow-wrap:anywhere;color:#fff}
.zyra-page-info-item.wide{grid-column:1/-1}
.zyra-page-profile-tabs{display:flex;gap:5px;overflow-x:auto;padding:10px 12px 12px;border-bottom:1px solid #47235e;scrollbar-width:none}
.zyra-page-profile-tabs button{flex:0 0 auto;background:transparent;border:1px solid transparent;color:#ddc9eb;border-radius:20px;padding:9px 13px;font-size:13px;font-weight:650;white-space:nowrap}
.zyra-page-profile-tabs button.active{background:linear-gradient(100deg,#801bff,#e52ac5);color:#fff}
.zyra-page-profile-tabs{position:sticky;top:0;z-index:5;background:#100819f2;backdrop-filter:blur(12px);box-shadow:0 5px 16px #0003}
.zyra-page-profile-tabs button{min-height:40px;padding:10px 17px;font-size:14px;transition:background .18s ease,transform .18s ease}
.zyra-page-profile-tabs button:active{transform:scale(.97)}
.zyra-page-feed-heading{display:flex;flex-direction:column;gap:3px;margin:0 0 12px;padding:12px 14px;background:linear-gradient(110deg,#241333,#181020);border:1px solid #49285e;border-radius:15px}
.zyra-page-feed-heading b{font-size:15px;color:#fff}
.zyra-page-feed-heading span{font-size:12px;color:#bdaaca}
.zyra-page-profile-content{min-height:180px}
@media(max-width:420px){.zyra-page-profile-tabs{gap:3px;padding-left:10px;padding-right:10px}.zyra-page-profile-tabs button{padding:9px 13px;font-size:13px}}

.zyra-page-profile-content{padding:12px}
.zyra-page-loop-item{background:#120b1c;border:1px solid #56306e;border-radius:17px;overflow:hidden;margin:0 0 13px}
.zyra-page-loop-item video{display:block;width:100%;max-height:65vh;background:#050308;object-fit:contain}
.zyra-page-loop-item p{padding:10px 12px;margin:0;white-space:pre-wrap}
body.zyra-light .zyra-page-profile-avatar{border-color:#fff}
body.zyra-light .zyra-page-profile-meta{color:#6c587b}
body.zyra-light .zyra-page-profile-actions button:not(.zyra-page-follow){background:#fff;color:#352044;border-color:#dfd1e8}
body.zyra-light .zyra-page-menu-panel,body.zyra-light .zyra-page-info{background:#fff;color:#24152f;border-color:#dfd1e8}
body.zyra-light .zyra-page-menu-panel button,body.zyra-light .zyra-page-info-item span,body.zyra-light .zyra-page-info-item a{color:#24152f}
body.zyra-light .zyra-page-info h3{color:#8b20d8}
body.zyra-light .zyra-page-info-item b{color:#765c88}
body.zyra-light .zyra-page-profile-tabs{border-color:#e5d9ed}
body.zyra-light .zyra-page-profile-tabs button{color:#60466e}
body.zyra-light .zyra-page-profile-tabs button.active{color:#fff}
/* Perfil de Página: sem cabeçalho de diretório; criação continua acessível pelo botão +. */
#pages .zyra-pages-heading{display:none!important}
/* Correção de composição: o perfil da Página ocupa o ecrã principal, sem a segunda navegação nem botão de voltar. */
body.zyra-page-open .tabs{display:none!important}
body.zyra-page-open #pages{padding:0!important}
body.zyra-page-open .zyra-pages-heading{display:none!important}
body.zyra-page-open #zyraPagesDirectory530{display:none!important}
body.zyra-page-open #zyraPageDetail530{margin:0!important;padding:0!important}
body.zyra-page-open .zyra-page-profile{border:0!important;border-radius:0!important;background:transparent!important;margin:0!important}
.zyra-page-profile-cover{height:clamp(205px,42vw,310px);border-radius:0!important}
.zyra-page-profile-identity{margin-top:-48px;padding:0 18px;gap:15px}
.zyra-page-profile-avatar{width:124px;height:124px;flex-basis:124px;border-width:5px}
.zyra-page-profile-title h2{font-size:clamp(23px,6vw,32px)}
.zyra-page-profile-actions{padding:14px 18px 10px}
.zyra-page-bio{font-size:15px;line-height:1.45;margin:4px 18px 14px;color:#f2e9f8;white-space:pre-wrap}
.zyra-page-profile-tabs{padding:10px 16px 12px;justify-content:flex-start}
.zyra-page-profile-content{padding:13px 16px}
.zyra-page-info{margin:0;padding:15px;border-radius:17px}
@media(max-width:390px){.zyra-page-profile-identity{gap:9px;padding:0 11px;margin-top:-40px}.zyra-page-profile-avatar{width:96px;height:96px;flex-basis:96px;border-width:4px}.zyra-page-profile-title h2{font-size:21px}.zyra-page-profile-actions{grid-template-columns:1.2fr 1fr 43px;gap:6px;padding:12px 10px}.zyra-page-profile-actions button{font-size:12px;padding:10px 5px}.zyra-page-bio{margin-left:12px;margin-right:12px}.zyra-page-profile-content{padding:10px 12px}}
@media(max-width:390px){.zyra-page-profile-identity{gap:9px;padding:0 11px;margin-top:-36px}.zyra-page-profile-avatar{width:88px;height:88px;flex-basis:88px;border-width:4px}.zyra-page-profile-title h2{font-size:21px}.zyra-page-profile-actions{grid-template-columns:1.2fr 1fr 43px;gap:6px;padding:12px 10px}.zyra-page-profile-actions button{font-size:12px;padding:10px 5px}.zyra-page-info{margin-left:10px;margin-right:10px}.zyra-page-info-grid{gap:9px}.zyra-page-profile-content{padding:10px}}
</style>
<script id="zyra-pages-profile-v52353">
(function(){
 if(window.__zyraPagesProfile52353)return;
 window.__zyraPagesProfile52353=true;
 const $=id=>document.getElementById(id);
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 let current=null,activeTab='Tudo';
 const pageAvatar=p=>p.avatar?`<img src="${esc(p.avatar)}" alt="Fotografia da Página">`:esc((p.name||'P').slice(0,1).toUpperCase());
 const safeUrl=u=>{u=String(u||'').trim();return /^https?:\/\//i.test(u)?u:''};
 function pageInfo(p){
   const rows=[
    ['Categoria',p.category||'Não indicada',''],
    ['Descrição',p.description||'Sem descrição.','wide'],
    ['Localização',p.location||'Não indicada',''],
    ['Website',p.website||'Não indicado',''],
    ['Contacto',p.contact||'Não indicado',''],
    ['Nome de utilizador',p.handle?'@'+p.handle:'Não indicado','']
   ];
   return `<section class="zyra-page-info"><h3>Informações da Página</h3><div class="zyra-page-info-grid">${rows.map(([k,v,w])=>`<div class="zyra-page-info-item ${w}"><b>${k}</b>${k==='Website'&&safeUrl(p.website)?`<a href="${esc(safeUrl(p.website))}" target="_blank" rel="noopener">${esc(p.website)}</a>`:`<span>${esc(v)}</span>`}</div>`).join('')}</div></section>`;
 }
 function pageMenu(p){
   return `<div class="zyra-page-menu-panel" id="zyraPageMenuPanel52353" hidden>
    ${p.is_admin?`<button onclick="editZYRAPage52352()">✎ Editar Página</button><button onclick="openZYRAPageStudio52352()">▥ Studio</button><button onclick="openZYRAPageSettings52352()">⚙ Definições</button><button onclick="document.getElementById('zyraPageAvatarUpload52355').click()">📷 Alterar foto de perfil</button><button onclick="document.getElementById('zyraPageCoverUpload52355').click()">🖼 Alterar capa</button>`:''}
    <button onclick="zyraPageProfileTab52353('Sobre');zyraPageToggleMenu52353()">ⓘ Sobre / Informações da Página</button>
    <button onclick="copyZYRAPageLink52352(${Number(p.id)})">↗ Copiar ligação da Página</button>
   </div>`;
 }
 function emptyTab(label){
   const messages={
    'Fotos':'Ainda não existem fotografias publicadas por esta Página.',
    'Loops':'Esta Página ainda não publicou Loops.',
    'Feed':'Ainda não há publicações recentes nesta Página.',
    'Tudo':'Ainda não há conteúdo publicado nesta Página.'
   };
   return `<div class="empty">${messages[label]||messages.Tudo}</div>`;
 }
 async function showTab(tab){
   activeTab=tab;
   const content=$('zyraPageProfileContent52353');
   const tabs=$('zyraPageProfileTabs52353');
   if(!content||!current)return;
   tabs.querySelectorAll('button').forEach(b=>b.classList.toggle('active',b.dataset.tab===tab));
   content.innerHTML='<div class="empty">A carregar…</div>';
   if(tab==='Sobre'){content.innerHTML=pageInfo(current);return;}
   if(tab==='Fotos'){content.innerHTML=emptyTab('Fotos');return;}
   if(tab==='Feed'||tab==='Tudo'||tab==='Loops'){
     try{
       const r=await socialRequest('/api/social/pages/loops?page_id='+Number(current.id));
       const loops=r.loops||[];
       const items=loops.map(x=>`<article class="zyra-page-loop-item"><video controls playsinline preload="metadata" src="${esc(x.video_data)}"></video>${x.caption?`<p>${esc(x.caption)}</p>`:''}</article>`).join('');
       content.innerHTML=items?(tab==='Feed'?`<div class="zyra-page-feed-heading"><b>Atividade recente</b><span>Conteúdo publicado por esta Página</span></div>${items}`:items):emptyTab(tab);
       return;
     }catch(e){content.innerHTML=`<div class="empty">${esc(e.message||'Não foi possível carregar o conteúdo da Página.')}</div>`;return;}
   }
   content.innerHTML=emptyTab(tab);
 }
 window.zyraPageProfileTab52353=showTab;
 window.zyraPageToggleMenu52353=function(){
   const m=$('zyraPageMenuPanel52353');if(m)m.hidden=!m.hidden;
 };
 window.zyraPageFollow52353=async function(id,on){
   try{await socialRequest('/api/social/pages/'+(on?'follow':'unfollow'),'POST',{page_id:Number(id)});toast(on?'Agora segues esta Página.':'Deixaste de seguir a Página.');await window.openZYRAPageAdvanced52352(id);await window.loadZYRAPages530();}
   catch(e){toast(e.message||'Não foi possível atualizar o seguimento.');}
 };
 window.zyraPageShare52353=async function(id){
   const url=location.origin+location.pathname+'?page='+Number(id);
   try{
     if(navigator.share){await navigator.share({title:current?.name||'Página ZYRA',url});}
     else if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(url);toast('Ligação da Página copiada.');}
     else{prompt('Copia a ligação da Página:',url);}
   }catch(e){if(e?.name!=='AbortError')prompt('Copia a ligação da Página:',url);}
 };
 const oldOpen=window.openZYRAPageAdvanced52352;
 window.openZYRAPageAdvanced52352=async function(id){
   try{
     const r=await socialRequest('/api/social/pages');
     const p=(r.pages||[]).find(x=>Number(x.id)===Number(id));
     if(!p){toast('Página não encontrada.');return;}
     current=p;
     /* Fecha qualquer ecrã anterior antes de mostrar a Página: evita perfil antigo duplicado. */
     if(typeof window.go==='function'){window.go('pages');}
     document.querySelectorAll('.screen').forEach(screen=>screen.classList.toggle('active',screen.id==='pages'));
     document.body.classList.add('zyra-page-open');
     $('zyraPagesDirectory530').hidden=true;
     const d=$('zyraPageDetail530');d.hidden=false;
     const coverStyle=p.cover
       ? `background-image:url('${esc(p.cover)}')`
       : 'background-image:linear-gradient(110deg,#35104d,#8b20ff,#ed35c7)';
     d.innerHTML=`
      <section class="zyra-page-profile">
       <div class="zyra-page-profile-cover" style="${coverStyle}"></div>
       <div class="zyra-page-profile-identity">
        <span class="zyra-page-profile-avatar">${pageAvatar(p)}</span>
        <div class="zyra-page-profile-title">
         <h2>${esc(p.name)}${p.verified?'<span class="zyra-page-verified">✓</span>':''}</h2>
         <div class="zyra-page-profile-meta">
          <span>${p.following?'A seguir':'Seguir'}</span>
          <span><b>${Number(p.followers||0).toLocaleString('pt-PT')}</b> seguidores</span>
         </div>
        </div>
       </div>
       <div class="zyra-page-profile-actions">
        ${p.is_admin
          ? '<button class="zyra-page-follow" onclick="openZYRAPageMenuOwner52353()">Gerir Página</button>'
          : `<button class="zyra-page-follow" onclick="zyraPageFollow52353(${Number(p.id)},${!p.following})">${p.following?'✓ A seguir':'＋ Seguir Página'}</button>`}
        <button class="zyra-page-share" onclick="zyraPageShare52353(${Number(p.id)})">↗ Partilhar</button>
        <button class="zyra-page-menu" aria-label="Mais opções" onclick="zyraPageToggleMenu52353()">•••</button>
       </div>
       ${pageMenu(p)}
       ${p.description?`<p class="zyra-page-bio">${esc(p.description)}</p>`:''}
       <nav class="zyra-page-profile-tabs" id="zyraPageProfileTabs52353" aria-label="Navegação da Página">
        ${['Fotos','Loops'].map((t,i)=>`<button type="button" data-tab="${t}" class="${i===0?'active':''}" onclick="zyraPageProfileTab52353('${t}')">${t==='Fotos'?'▧ Fotos':'▷ Loops'}</button>`).join('')}
       </nav>
       <div class="zyra-page-profile-content" id="zyraPageProfileContent52353"></div>
       ${p.is_admin?'<input id="zyraPageAvatarUpload52355" type="file" accept="image/jpeg,image/png,image/webp" hidden onchange="uploadZYRAPageImage52355(\'avatar\',this)"><input id="zyraPageCoverUpload52355" type="file" accept="image/jpeg,image/png,image/webp" hidden onchange="uploadZYRAPageImage52355(\'cover\',this)">':''}
      </section>`;
     await showTab('Fotos');
     window.scrollTo({top:0,behavior:'smooth'});
   }catch(e){toast(e.message||'Não foi possível abrir a Página.');}
 };
 window.uploadZYRAPageImage52355=async function(kind,input){
   if(!current||!current.is_admin||!input?.files?.[0])return;
   const file=input.files[0],limit=kind==='avatar'?5*1024*1024:2*1024*1024;
   if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>limit){toast(kind==='avatar'?'A foto de perfil deve ser JPG, PNG ou WebP e ter até 5 MB.':'A capa deve ser JPG, PNG ou WebP e ter até 2 MB.');input.value='';return;}
   try{
     const data=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(new Error('Não foi possível ler a imagem.'));reader.readAsDataURL(file)});
     const p=current;
     const payload={page_id:p.id,name:p.name,category:p.category||'',description:p.description||'',avatar:kind==='avatar'?data:(p.avatar||''),cover:kind==='cover'?data:(p.cover||''),privacy:p.privacy||'public',handle:p.handle||'',website:p.website||'',contact:p.contact||'',location:p.location||'',action_label:p.action_label||'',action_url:p.action_url||''};
     await socialRequest('/api/social/pages/update','POST',payload);
     toast(kind==='avatar'?'Foto de perfil atualizada.':'Capa atualizada.');
     await window.openZYRAPageAdvanced52352(p.id);
     await window.loadZYRAPages530();
   }catch(e){toast(e.message||'Não foi possível atualizar a imagem.');}
   finally{input.value='';}
 };
 window.openZYRAPageMenuOwner52353=function(){
   const m=$('zyraPageMenuPanel52353');if(m)m.hidden=false;
 };
 window.closeZYRAPageAdvanced52352=function(){
   document.body.classList.remove('zyra-page-open');
   $('zyraPageDetail530').hidden=true;
   $('zyraPagesDirectory530').hidden=false;
   current=null;
   loadZYRAPages530();
 };
 const oldLoad=window.loadZYRAPages530;
 window.loadZYRAPages530=async function(){
   await oldLoad();
   const box=$('zyraPagesList530');if(!box)return;
   try{
    const r=await socialRequest('/api/social/pages');
    box.innerHTML=(r.pages||[]).map(p=>`<div class="zyra-page-result"><span class="zyra-page-avatar">${pageAvatar(p)}</span><span class="zyra-page-result-main"><b>${esc(p.name)}</b><small class="small">${Number(p.followers||0)} seguidores</small></span><button class="miniAction" onclick="openZYRAPageAdvanced52352(${Number(p.id)})">Ver Página</button></div>`).join('')||'<div class="empty">Ainda não existem Páginas. Cria a primeira!</div>';
    const mine=$('zyraMyPages530');
    if(mine)mine.innerHTML=(r.pages||[]).filter(p=>p.is_admin).map(p=>`<button class="rowline" style="width:100%;background:none;color:inherit;text-align:left" onclick="openZYRAPageAdvanced52352(${Number(p.id)})"><b>${esc(p.name)}</b><span class="small">${Number(p.followers||0)} seguidores</span></button>`).join('')||'Ainda não administras nenhuma Página.';
   }catch(e){box.textContent=e.message;}
 };
 // A nomenclatura de Loops substitui Reels nas opções visíveis da pesquisa.
 document.addEventListener('DOMContentLoaded',()=>{
   const tabs=$('zyraSearchTabs52352');
   if(tabs){const b=tabs.querySelector('[data-kind="reels"]');if(b)b.textContent='Loops';}
 });
})();
</script>
"""
HTML = HTML.replace("</body></html>", _ZYRA_V52353_UI + "</body></html>", 1)
HTML = HTML.replace("</body></html>", r"""<style id="zyra-page-single-screen-v52357">
/* Apenas o ecrã da Página fica visível; impede sobreposição do perfil anterior. */
body.zyra-page-open .screen:not(#pages){display:none!important}
body.zyra-page-open #pages{display:block!important}
body.zyra-page-open #zyraPageDetail530{display:block!important}
body.zyra-page-open #zyraPageDetail530[hidden]{display:block!important}
body.zyra-page-open #zyraPagesDirectory530{display:none!important}
body.zyra-page-open .zyra-page-profile{display:block!important;position:relative!important}
body.zyra-page-open .zyra-page-bio{display:block!important;position:relative!important;margin:4px 18px 14px!important;line-height:1.45!important;white-space:pre-wrap!important}
</style></body></html>""", 1)

HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.57</title>', HTML, count=1)






# ZYRA V5.23.56 — navegação interna das Páginas e limites corretos para imagens.
# A capa de 2 MB pode ocupar aproximadamente 2,8 MB em Base64; o campo recebe 3 MB.

# ZYRA V5.23.61 — correção de ecrã único ao abrir perfis de Página.


# ============================================================
# ZYRA V5.23.58 — Identidade da Página no Feed principal.
# Migração estritamente aditiva: não elimina nem recria dados/tabelas.
# ============================================================
import base64 as _zyra_base64
import io as _zyra_io

# O limite global já comporta imagens em Base64 de até 5 MB e os campos JSON.
MAX_BODY = max(MAX_BODY, 18 * 1024 * 1024)

_ZYRA_V558_INIT_PREVIOUS = init_db
def init_db():
    _ZYRA_V558_INIT_PREVIOUS()
    with connect_db() as db:
        cols = {r['name'] for r in db.execute("PRAGMA table_info(social_posts)").fetchall()}
        if 'page_id' not in cols:
            db.execute("ALTER TABLE social_posts ADD COLUMN page_id INTEGER")
        page_cols={r['name'] for r in db.execute("PRAGMA table_info(zyra_pages)").fetchall()}
        if 'verified' not in page_cols:
            db.execute("ALTER TABLE zyra_pages ADD COLUMN verified INTEGER NOT NULL DEFAULT 0")
        db.executescript("""
        CREATE INDEX IF NOT EXISTS idx_social_posts_page_time
          ON social_posts(page_id,created_at DESC);
        CREATE TABLE IF NOT EXISTS zyra_page_post_reactions(
          post_id INTEGER NOT NULL, page_id INTEGER NOT NULL, reaction TEXT NOT NULL,
          created_at REAL NOT NULL, PRIMARY KEY(post_id,page_id),
          FOREIGN KEY(post_id) REFERENCES social_posts(id) ON DELETE CASCADE,
          FOREIGN KEY(page_id) REFERENCES zyra_pages(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_page_post_comments(
          id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER NOT NULL,
          page_id INTEGER NOT NULL, body TEXT NOT NULL, parent_comment_id INTEGER,
          parent_social_comment_id INTEGER, created_at REAL NOT NULL,
          FOREIGN KEY(post_id) REFERENCES social_posts(id) ON DELETE CASCADE,
          FOREIGN KEY(page_id) REFERENCES zyra_pages(id) ON DELETE CASCADE,
          FOREIGN KEY(parent_comment_id) REFERENCES zyra_page_post_comments(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS zyra_page_post_shares(
          id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER NOT NULL,
          page_id INTEGER NOT NULL, created_at REAL NOT NULL,
          FOREIGN KEY(post_id) REFERENCES social_posts(id) ON DELETE CASCADE,
          FOREIGN KEY(page_id) REFERENCES zyra_pages(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_zyra_page_post_comments
          ON zyra_page_post_comments(post_id,created_at);
        """)
        comment_cols={r['name'] for r in db.execute("PRAGMA table_info(zyra_page_post_comments)").fetchall()}
        if 'parent_social_comment_id' not in comment_cols:
            db.execute("ALTER TABLE zyra_page_post_comments ADD COLUMN parent_social_comment_id INTEGER")


def _zyra_v558_page_member(db, page_id, user_id):
    return db.execute("""SELECT p.id,p.name,p.avatar,p.cover,
        CASE WHEN p.owner_id=? THEN 'admin' ELSE COALESCE(m.role,'editor') END AS role
        FROM zyra_pages p LEFT JOIN zyra_page_members m ON m.page_id=p.id AND m.user_id=?
        WHERE p.id=? AND (p.owner_id=? OR m.role IN ('admin','editor'))""",
        (int(user_id), int(user_id), int(page_id), int(user_id))).fetchone()

_ZYRA_V558_GET_PREVIOUS = ZYRAHandler.do_GET
def _zyra_v558_get(self):
    from urllib.parse import urlparse, parse_qs
    parsed=urlparse(self.path); route=parsed.path; query=parse_qs(parsed.query)
    if route == '/api/social/pages/mine':
        user=self.current_user()
        if not user:
            self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        with connect_db() as db:
            rows=db.execute("""SELECT p.id,p.name,p.avatar,p.cover,p.category,p.description,
                CASE WHEN p.owner_id=? THEN 'admin' ELSE COALESCE(m.role,'editor') END AS role,
                (SELECT COUNT(*) FROM zyra_page_follows f WHERE f.page_id=p.id) followers
                FROM zyra_pages p LEFT JOIN zyra_page_members m ON m.page_id=p.id AND m.user_id=?
                WHERE p.owner_id=? OR (m.user_id=? AND m.role IN ('admin','editor'))
                GROUP BY p.id ORDER BY p.name COLLATE NOCASE""",
                (user['id'],user['id'],user['id'],user['id'])).fetchall()
        self.send_json(200,{'pages':[dict(x) for x in rows]}); return
    if route == '/api/social/feed':
        user=self.current_user()
        if not user:
            self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        try:
            limit=max(1,min(int(query.get('limit',['30'])[0]),50)); offset=max(0,int(query.get('offset',['0'])[0]))
        except (TypeError,ValueError):
            self.send_json(400,{'error':'Paginação inválida.'}); return
        personal=self.social_feed(user['id'],limit,offset)
        active_page_id=int(query.get('acting_page_id',['0'])[0] or 0)
        with connect_db() as db:
            if active_page_id and not _zyra_v558_page_member(db,active_page_id,user['id']): active_page_id=0
            rows=db.execute("""SELECT p.id,p.user_id,p.page_id,p.body,p.image,p.audience,p.created_at,
                    pg.name AS page_name,pg.avatar AS page_avatar,
                    (SELECT COUNT(*) FROM social_likes l WHERE l.post_id=p.id) +
                    (SELECT COUNT(*) FROM zyra_page_post_reactions pr WHERE pr.post_id=p.id) AS likes,
                    (SELECT pr.reaction FROM zyra_page_post_reactions pr WHERE pr.post_id=p.id AND pr.page_id=?) AS page_reaction,
                    (SELECT l.reaction FROM social_likes l WHERE l.post_id=p.id AND l.user_id=?) AS my_reaction,
                    (SELECT COUNT(*) FROM zyra_page_follows pf WHERE pf.page_id=pg.id) AS page_followers,
                    EXISTS(SELECT 1 FROM zyra_page_follows pf WHERE pf.page_id=pg.id AND pf.user_id=?) AS page_following,
                    EXISTS(SELECT 1 FROM zyra_page_members pm WHERE pm.page_id=pg.id AND pm.user_id=? AND pm.role IN ('admin','editor')) AS page_is_admin
                FROM social_posts p JOIN zyra_pages pg ON pg.id=p.page_id
                WHERE p.page_id IS NOT NULL AND (pg.privacy='public' OR EXISTS(
                  SELECT 1 FROM zyra_page_members m WHERE m.page_id=pg.id AND m.user_id=?))
                ORDER BY p.created_at DESC LIMIT ? OFFSET ?""",
                (active_page_id,user['id'],user['id'],user['id'],user['id'],limit,offset)).fetchall()
            page_post_ids={int(r['id']) for r in rows}
            personal=[x for x in personal if int(x.get('id',0)) not in page_post_ids]
            page_items=[]
            for row in rows:
                item=dict(row)
                item.update({'name':item.pop('page_name'),'avatar':item.pop('page_avatar'),
                    'owner_id':item['user_id'],'owner':'page','is_page_post':True,
                    'page_followers':int(item.get('page_followers') or 0),'page_following':bool(item.get('page_following')),'page_is_admin':bool(item.get('page_is_admin')),
                    'time':time.strftime('%d/%m/%Y %H:%M',time.localtime(item.pop('created_at'))),
                    'text':item.pop('body'),'liked':bool(item.get('page_reaction') if active_page_id else item.get('my_reaction')),
                    'my_reaction':(item.get('page_reaction') if active_page_id else item.get('my_reaction')) or '',
                    'is_saved':bool(db.execute('SELECT 1 FROM social_saved_posts WHERE post_id=? AND user_id=?',(item['id'],user['id'])).fetchone())})
                counts={emoji:0 for emoji in ('❤️','😂','😮','😢','😡','🔥')}
                for rr in db.execute("SELECT reaction,COUNT(*) total FROM social_likes WHERE post_id=? GROUP BY reaction",(item['id'],)).fetchall():
                    if rr['reaction'] in counts: counts[rr['reaction']]+=rr['total']
                for rr in db.execute("SELECT reaction,COUNT(*) total FROM zyra_page_post_reactions WHERE post_id=? GROUP BY reaction",(item['id'],)).fetchall():
                    if rr['reaction'] in counts: counts[rr['reaction']]+=rr['total']
                item['reaction_counts']=counts
                comments=[dict(c) for c in db.execute("""SELECT c.id+1000000000 AS id,c.body AS text,
                    CASE WHEN c.parent_comment_id IS NOT NULL THEN c.parent_comment_id+1000000000
                         ELSE c.parent_social_comment_id END AS parent_comment_id,
                    pg.name AS name,0 AS likes,0 AS liked,1 AS is_page_comment
                    FROM zyra_page_post_comments c JOIN zyra_pages pg ON pg.id=c.page_id
                    WHERE c.post_id=? ORDER BY c.created_at ASC LIMIT 80""",(item['id'],)).fetchall()]
                comments += [dict(c) for c in db.execute("""SELECT c.id,c.body AS text,c.parent_comment_id,u.name,
                    (SELECT COUNT(*) FROM social_comment_likes cl WHERE cl.comment_id=c.id) AS likes,
                    EXISTS(SELECT 1 FROM social_comment_likes cl WHERE cl.comment_id=c.id AND cl.user_id=?) AS liked
                    FROM social_comments c JOIN auth_users u ON u.id=c.user_id
                    WHERE c.post_id=? ORDER BY c.created_at ASC LIMIT 80""",(user['id'],item['id'])).fetchall()]
                item['comments']=comments
                page_items.append(item)
        merged=sorted(personal+page_items,key=lambda x:x.get('created_at',0) if 'created_at' in x else time.mktime(time.strptime(x.get('time','01/01/1970 00:00'),'%d/%m/%Y %H:%M')),reverse=True)
        self.send_json(200,{'posts':merged[:limit]}); return
    return _ZYRA_V558_GET_PREVIOUS(self)
ZYRAHandler.do_GET=_zyra_v558_get

_ZYRA_V558_POST_PREVIOUS = ZYRAHandler.do_POST
def _zyra_v558_post(self):
    if not self.path.startswith('/api/social/'):
        return _ZYRA_V558_POST_PREVIOUS(self)
    user=self.current_user()
    if not user:
        self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
    try:
        raw=self.rfile.read(int(self.headers.get('Content-Length','0')))
        payload=json.loads(raw.decode('utf-8'))
    except Exception as e:
        self.send_json(400,{'error':str(e)}); return
    page_id=payload.get('page_id') or payload.get('acting_page_id')
    # Publicação em nome da Página: page_id é validado no servidor.
    if self.path == '/api/social/loops' and page_id:
        caption=str(payload.get('caption','')).strip()[:500]
        video=str(payload.get('video','')); mime=str(payload.get('mime_type','video/mp4')).lower()
        if mime not in ('video/mp4','video/webm','video/quicktime') or not video.startswith('data:'+mime+';base64,') or len(video.encode('utf-8'))>12*1024*1024:
            self.send_json(400,{'error':'Vídeo inválido ou demasiado grande (máximo 9 MB).'}); return
        with connect_db() as db:
            page=_zyra_v558_page_member(db,page_id,user['id'])
            if not page: self.send_json(403,{'error':'Não administras esta Página.'}); return
            cur=db.execute('INSERT INTO zyra_page_loops(page_id,caption,video_data,mime_type,created_at) VALUES(?,?,?,?,?)',(int(page_id),caption,video,mime,time.time()))
        self.send_json(201,{'ok':True,'loop_id':cur.lastrowid,'page_id':int(page_id)}); return
    if self.path == '/api/social/posts' and page_id:
        body=str(payload.get('text','')).strip(); img=str(payload.get('image',''))
        if not body and not img: self.send_json(400,{'error':'Escreve uma publicação ou escolhe uma imagem.'}); return
        if len(body)>5000 or len(img)>12*1024*1024 or (img and not img.startswith('data:image/')):
            self.send_json(400,{'error':'Publicação ou imagem inválida/demasiado grande.'}); return
        with connect_db() as db:
            page=_zyra_v558_page_member(db,page_id,user['id'])
            if not page: self.send_json(403,{'error':'Não administras esta Página.'}); return
            cur=db.execute("INSERT INTO social_posts(user_id,page_id,body,image,audience,created_at) VALUES(?,?,?,?,?,?)",
                (user['id'],int(page_id),body,img,'public',time.time()))
        self.send_json(201,{'ok':True,'post_id':cur.lastrowid,'page_id':int(page_id)}); return
    # Reações em nome da Página, sem confundir com a reação pessoal do administrador.
    if self.path in ('/api/social/reaction','/api/social/like') and page_id:
        pid=int(payload.get('post_id',0)); reaction=str(payload.get('reaction','❤️')).strip()
        if reaction not in {'❤️','😂','😮','😢','😡','🔥'}:
            self.send_json(400,{'error':'Reação inválida.'}); return
        with connect_db() as db:
            page=_zyra_v558_page_member(db,page_id,user['id'])
            post=db.execute('SELECT id FROM social_posts WHERE id=?',(pid,)).fetchone()
            if not page: self.send_json(403,{'error':'Não administras esta Página.'}); return
            if not post: self.send_json(404,{'error':'Publicação não encontrada.'}); return
            old=db.execute('SELECT reaction FROM zyra_page_post_reactions WHERE post_id=? AND page_id=?',(pid,int(page_id))).fetchone()
            if old and old['reaction']==reaction:
                db.execute('DELETE FROM zyra_page_post_reactions WHERE post_id=? AND page_id=?',(pid,int(page_id))); selected=None
            else:
                db.execute('INSERT INTO zyra_page_post_reactions(post_id,page_id,reaction,created_at) VALUES(?,?,?,?) ON CONFLICT(post_id,page_id) DO UPDATE SET reaction=excluded.reaction,created_at=excluded.created_at',(pid,int(page_id),reaction,time.time())); selected=reaction
            total=db.execute('SELECT (SELECT COUNT(*) FROM social_likes WHERE post_id=?)+(SELECT COUNT(*) FROM zyra_page_post_reactions WHERE post_id=?)',(pid,pid)).fetchone()[0]
        self.send_json(200,{'ok':True,'reaction':selected,'liked':bool(selected),'likes':total}); return
    if self.path == '/api/social/posts/share' and page_id:
        pid=int(payload.get('post_id',0))
        with connect_db() as db:
            page=_zyra_v558_page_member(db,page_id,user['id'])
            if not page: self.send_json(403,{'error':'Não administras esta Página.'}); return
            if not db.execute('SELECT 1 FROM social_posts WHERE id=?',(pid,)).fetchone(): self.send_json(404,{'error':'Publicação não encontrada.'}); return
            db.execute('INSERT INTO zyra_page_post_shares(post_id,page_id,created_at) VALUES(?,?,?)',(pid,int(page_id),time.time()))
        self.send_json(200,{'ok':True}); return
    if self.path == '/api/social/reply' and page_id:
        pid=int(payload.get('post_id',0)); raw_parent=int(payload.get('comment_id',0)); parent=raw_parent-1000000000 if raw_parent>=1000000000 else raw_parent; body=str(payload.get('text','')).strip()
        if not body or len(body)>1000: self.send_json(400,{'error':'A resposta deve ter entre 1 e 1000 caracteres.'}); return
        with connect_db() as db:
            page=_zyra_v558_page_member(db,page_id,user['id'])
            if not page: self.send_json(403,{'error':'Não administras esta Página.'}); return
            if not db.execute('SELECT 1 FROM social_posts WHERE id=?',(pid,)).fetchone(): self.send_json(404,{'error':'Publicação não encontrada.'}); return
            page_parent=(raw_parent>=1000000000) and bool(db.execute('SELECT 1 FROM zyra_page_post_comments WHERE id=? AND post_id=?',(parent,pid)).fetchone())
            social_parent=(raw_parent<1000000000) and bool(db.execute('SELECT 1 FROM social_comments WHERE id=? AND post_id=?',(parent,pid)).fetchone())
            if not page_parent and not social_parent: self.send_json(404,{'error':'Comentário original não encontrado.'}); return
            cur=db.execute('INSERT INTO zyra_page_post_comments(post_id,page_id,body,parent_comment_id,parent_social_comment_id,created_at) VALUES(?,?,?,?,?,?)',(pid,int(page_id),body,parent if page_parent else None,parent if social_parent else None,time.time()))
        self.send_json(201,{'ok':True,'comment_id':cur.lastrowid}); return
    if self.path == '/api/social/comment' and page_id:
        pid=int(payload.get('post_id',0)); body=str(payload.get('text','')).strip(); parent=payload.get('parent_comment_id')
        if not body or len(body)>1000: self.send_json(400,{'error':'O comentário deve ter entre 1 e 1000 caracteres.'}); return
        with connect_db() as db:
            page=_zyra_v558_page_member(db,page_id,user['id'])
            if not page: self.send_json(403,{'error':'Não administras esta Página.'}); return
            if not db.execute('SELECT 1 FROM social_posts WHERE id=?',(pid,)).fetchone(): self.send_json(404,{'error':'Publicação não encontrada.'}); return
            if parent and not db.execute('SELECT 1 FROM zyra_page_post_comments WHERE id=? AND post_id=?',(int(parent),pid)).fetchone():
                self.send_json(400,{'error':'Comentário original não encontrado.'}); return
            cur=db.execute('INSERT INTO zyra_page_post_comments(post_id,page_id,body,parent_comment_id,created_at) VALUES(?,?,?,?,?)',(pid,int(page_id),body,int(parent) if parent else None,time.time()))
        self.send_json(201,{'ok':True,'comment_id':cur.lastrowid,'name':page['name']}); return
    # Endpoints pessoais continuam a executar exatamente a implementação anterior.
    self.rfile=_zyra_io.BytesIO(raw)
    return _ZYRA_V558_POST_PREVIOUS(self)
ZYRAHandler.do_POST=_zyra_v558_post

# Limites reais de imagem das Páginas: validação de conteúdo Base64 no servidor.
def _zyra_v558_validate_page_image(value, max_bytes, label):
    if not value: return
    import re as _re
    m=_re.match(r'^data:(image/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$',value)
    if not m: raise ValueError(f'{label}: usa JPG, PNG ou WebP válido.')
    try: raw=_zyra_base64.b64decode(m.group(2),validate=True)
    except Exception: raise ValueError(f'{label}: imagem Base64 inválida.')
    if len(raw)>max_bytes: raise ValueError(f'{label}: máximo de {max_bytes//(1024*1024)} MB.')

_ZYRA_V558_PAGE_POST_PREVIOUS=ZYRAHandler.do_POST
def _zyra_v558_page_image_post(self):
    if self.path not in ('/api/social/pages/create','/api/social/pages/update'):
        return _ZYRA_V558_PAGE_POST_PREVIOUS(self)
    user=self.current_user()
    if not user:
        self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
    try:
        raw=self.rfile.read(int(self.headers.get('Content-Length','0')))
        payload=json.loads(raw.decode('utf-8'))
        _zyra_v558_validate_page_image(str(payload.get('avatar','')),5*1024*1024,'Fotografia de perfil')
        _zyra_v558_validate_page_image(str(payload.get('cover','')),2*1024*1024,'Fotografia de capa')
    except Exception as e:
        self.send_json(400,{'error':str(e)}); return
    self.rfile=_zyra_io.BytesIO(raw)
    return _ZYRA_V558_PAGE_POST_PREVIOUS(self)
ZYRAHandler.do_POST=_zyra_v558_page_image_post

# Aumenta os campos de armazenamento sem alterar os dados existentes.
# A UI mantém a criação/edição de Página já existente e apenas atualiza os limites.
HTML = HTML.replace('readImage(\'zPageAvatar52352\',1*1024*1024)', 'readImage(\'zPageAvatar52352\',5*1024*1024)')
HTML = HTML.replace('readImage(\'zPageCover52352\',2*1024*1024)', 'readImage(\'zPageCover52352\',2*1024*1024)')
HTML = HTML.replace("const file=input.files[0],limit=kind==='avatar'?5*1024*1024:2*1024*1024;", "const file=input.files[0],limit=kind==='avatar'?5*1024*1024:2*1024*1024;")
HTML = HTML.replace('ter até 1 MB.', 'ter até 5 MB.')
HTML = HTML.replace("avatar:String(payload.get('avatar',''))[:1500000]", "avatar:String(payload.get('avatar',''))[:7500000]")
HTML = HTML.replace("'avatar':str(payload.get('avatar',''))[:7500000]", "'avatar':str(payload.get('avatar',''))[:7500000]")

_ZYRA_V558_UI = r"""
<style id="zyra-v52358-identity-style">
.zyra-identity-switch{display:flex;align-items:center;gap:9px;margin:10px 0 12px;padding:9px 11px;border:1px solid #60317a;border-radius:16px;background:linear-gradient(110deg,#241331,#171020)}
.zyra-identity-switch .zyra-identity-face{width:37px;height:37px;flex:0 0 37px;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:linear-gradient(135deg,#7d20ff,#e52bc5);font-weight:800}
.zyra-identity-face img{width:100%;height:100%;object-fit:cover}.zyra-identity-copy{flex:1;min-width:0}.zyra-identity-copy b{display:block;font-size:13px}.zyra-identity-copy small{display:block;color:#c3afd2;font-size:11px}.zyra-identity-switch select{max-width:48%;min-width:115px;background:#2a1937;color:white;border:1px solid #74428d;border-radius:11px;padding:8px;font-size:12px}
.zyra-page-post-mark{font-size:10px;color:#d9a5ff;background:#64218a55;border:1px solid #8545a5;border-radius:9px;padding:3px 7px;margin-left:5px}
body.zyra-light .zyra-identity-switch{background:#fff;border-color:#dfcce9}body.zyra-light .zyra-identity-copy small{color:#725d80}body.zyra-light .zyra-identity-switch select{background:#f4eafa;color:#352044;border-color:#d8bde8}
</style>
<script id="zyra-v52358-identity-script">
(()=>{
 const $v=id=>document.getElementById(id);
 let zyraIdentityPages=[],zyraIdentityPageId=Number(localStorage.getItem('zyra_active_page_id')||0)||0;
 const activePage=()=>zyraIdentityPages.find(p=>Number(p.id)===zyraIdentityPageId)||null;
 const face=p=>p?.avatar?`<img src="${String(p.avatar).replace(/&/g,'&amp;').replace(/\"/g,'&quot;')}" alt="">`:((p?.name||'P').slice(0,1).toUpperCase());
 function identityMarkup(){return `<div class="zyra-identity-switch" id="zyraIdentitySwitch"><span class="zyra-identity-face" id="zyraIdentityFace">${face(activePage())}</span><span class="zyra-identity-copy"><b id="zyraIdentityName">${activePage()?.name||currentUser?.name||'Conta pessoal'}</b><small id="zyraIdentityHint">${activePage()?'A utilizar a ZYRA como Página':'A utilizar a tua conta pessoal'}</small></span><select id="zyraIdentitySelect" aria-label="Alternar identidade"><option value="0">Conta pessoal</option>${zyraIdentityPages.map(p=>`<option value="${Number(p.id)}">${String(p.name).replace(/&/g,'&amp;').replace(/</g,'&lt;')}</option>`).join('')}</select></div>`}
 function renderIdentity(){
   const home=$v('home');if(!home)return;
   let sw=$v('zyraIdentityMount');if(!sw){sw=document.createElement('div');sw.id='zyraIdentityMount';const composer=home.querySelector('.composer');if(composer)composer.parentNode.insertBefore(sw,composer);else home.prepend(sw)}
   sw.innerHTML=identityMarkup();const sel=$v('zyraIdentitySelect');if(sel){sel.value=String(zyraIdentityPageId);sel.onchange=()=>setIdentity(Number(sel.value)||0)}
   const p=activePage(),av=$v('miniAvatar');if(av){av.innerHTML=face(p||{name:currentUser?.name,avatar:currentUser?.avatar});}
   const q=$v('quickPostText');if(q)q.placeholder=p?`Publicar como ${p.name}...`:'O que queres partilhar hoje?';
 }
 async function loadIdentityPages(){
   try{const r=await socialRequest('/api/social/pages/mine');zyraIdentityPages=r.pages||[];
     if(zyraIdentityPageId&&!zyraIdentityPages.some(p=>Number(p.id)===zyraIdentityPageId)){zyraIdentityPageId=0;localStorage.removeItem('zyra_active_page_id')}
   }catch(e){zyraIdentityPages=[];zyraIdentityPageId=0;localStorage.removeItem('zyra_active_page_id')}
   renderIdentity();
 }
 async function setIdentity(id){
   if(id&&!zyraIdentityPages.some(p=>Number(p.id)===id)){toast('Não administras esta Página.');return}
   zyraIdentityPageId=id;if(id)localStorage.setItem('zyra_active_page_id',String(id));else localStorage.removeItem('zyra_active_page_id');
   renderIdentity();await loadSocialFeed(true);toast(id?'Agora estás a utilizar a ZYRA como Página.':'Voltaste à tua conta pessoal.');
 }
 window.zyraActivePageIdentity=activePage;
 window.zyraSetPageIdentity=setIdentity;
 window.zyraLoadPageIdentities=loadIdentityPages;
 // Injecta o contexto apenas nos endpoints de publicação/interação; o servidor valida a associação.
 const originalRequest=window.socialRequest;
 if(typeof originalRequest==='function'&&!originalRequest.__zyraIdentityWrapped){
   const wrapped=function(url,method='GET',data){
     if(typeof url==='string'&&zyraIdentityPageId&&String(method||'GET').toUpperCase()==='GET'&&url.split('?')[0]==='/api/social/feed')
       url+=(url.includes('?')?'&':'?')+'acting_page_id='+encodeURIComponent(zyraIdentityPageId);
     if(data&&typeof data==='object'&&zyraIdentityPageId&&['/api/social/posts','/api/social/loops','/api/social/reaction','/api/social/like','/api/social/comment','/api/social/reply','/api/social/posts/share'].includes(String(url).split('?')[0]))
       data={...data,page_id:zyraIdentityPageId};
     return originalRequest.call(this,url,method,data);
   };
   wrapped.__zyraIdentityWrapped=true;window.socialRequest=wrapped;
 }
 const oldShare=window.sharePost;
 if(typeof oldShare==='function')window.sharePost=async function(id){
   if(zyraIdentityPageId){try{await socialRequest('/api/social/posts/share','POST',{post_id:Number(id),page_id:zyraIdentityPageId})}catch(e){toast(e.message||'Não foi possível partilhar como Página.');return}}
   return oldShare.apply(this,arguments);
 };
 const oldCard=window.socialPostCard;
 if(typeof oldCard==='function')window.socialPostCard=function(p){
   let h=oldCard(p);
   if(p?.is_page_post){
     h=h.replace('</b>','</b><span class="zyra-page-post-mark">Página</span>');
     h=h.replace(`onclick="viewUserProfile(${Number(p.owner_id)})"`,`onclick="openZYRAPageAdvanced52352(${Number(p.page_id)})"`);
   }
   return h;
 };
 const oldEnter=window.enterZYRA;
 if(typeof oldEnter==='function')window.enterZYRA=async function(user){const result=await oldEnter.apply(this,arguments);await loadIdentityPages();return result};
 document.addEventListener('DOMContentLoaded',()=>{if(window.currentUser?.id)loadIdentityPages()});
 const oldAuth=window.loadSocialFeed;
 if(typeof oldAuth==='function'){
   const originalGo=window.go;
   if(typeof originalGo==='function')window.go=function(id,el){const r=originalGo.apply(this,arguments);if(id==='home')renderIdentity();return r};
 }
 window.addEventListener('zyra:login',loadIdentityPages);
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V558_UI + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.58</title>', HTML, count=1)


# V5.23.59 — o botão Z (Início) também sai corretamente do modo de perfil de Página.
_ZYRA_V559_HOME_FIX = r"""
<script id="zyra-v52359-home-fix">
(function(){
  function returnToZYRAHome(ev, button){
    if(ev){ev.preventDefault();ev.stopPropagation();if(ev.stopImmediatePropagation)ev.stopImmediatePropagation();}
    // O modo de perfil de Página aplicava CSS que escondia todas as outras telas.
    document.body.classList.remove('zyra-page-open');
    const detail=document.getElementById('zyraPageDetail530');
    const directory=document.getElementById('zyraPagesDirectory530');
    if(detail)detail.hidden=true;
    if(directory)directory.hidden=false;
    // Não altera a identidade pessoal/Página selecionada; apenas regressa ao Feed.
    if(typeof window.go==='function')window.go('home',button||document.querySelector('.zyraMini'));
    else {
      document.querySelectorAll('.screen').forEach(s=>s.classList.toggle('active',s.id==='home'));
      if(typeof window.loadSocialFeed==='function')window.loadSocialFeed(true);
    }
    window.scrollTo({top:0,behavior:'smooth'});
  }
  window.returnToZYRAHome=returnToZYRAHome;
  document.querySelectorAll('.zyraMini').forEach(btn=>{
    btn.addEventListener('click',ev=>returnToZYRAHome(ev,btn),true);
  });
  // O logótipo Z no cabeçalho também funciona como atalho para Início.
  document.querySelectorAll('.brand .logo').forEach(logo=>{
    logo.setAttribute('role','button');logo.setAttribute('tabindex','0');
    logo.setAttribute('aria-label','Ir para o Feed principal');
    logo.style.cursor='pointer';
    logo.addEventListener('click',ev=>returnToZYRAHome(ev,logo),true);
    logo.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){returnToZYRAHome(ev,logo)} });
  });
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V559_HOME_FIX + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.59</title>', HTML, count=1)


# ZYRA V5.23.60 — restaura a navegação global ao sair de uma Página.
# O modo de perfil público só pode ocultar a navegação enquanto a Página está aberta.
_ZYRA_V560_NAV_FIX = r"""
<style id="zyra-v52360-navigation-fix">
/* Nunca esconder a navegação principal depois de sair do perfil público de Página. */
body:not(.zyra-page-open) .tabs{display:flex!important;visibility:visible!important}
body:not(.zyra-page-open) .bottom{display:flex!important;visibility:visible!important}
body:not(.zyra-page-open) .screen.active{display:block!important}
</style>
<script id="zyra-v52360-navigation-script">
(function(){
  function leavePageMode(){
    document.body.classList.remove('zyra-page-open');
    const detail=document.getElementById('zyraPageDetail530');
    const directory=document.getElementById('zyraPagesDirectory530');
    if(detail)detail.hidden=true;
    if(directory)directory.hidden=false;
  }
  // Envolve a função de navegação já existente sem perder os seus carregamentos.
  const previousGo=window.go;
  if(typeof previousGo==='function'&&!previousGo.__zyra560Wrapped){
    const fixedGo=function(id){
      if(id!=='pages')leavePageMode();
      const result=previousGo.apply(this,arguments);
      if(id==='home'){
        // Recarrega sempre o Feed principal, mesmo depois de sair de uma Página.
        if(typeof window.loadSocialFeed==='function')Promise.resolve(window.loadSocialFeed(true)).catch(()=>{});
        if(typeof window.zyraLoadPageIdentities==='function')window.zyraLoadPageIdentities();
      }
      if(id==='messages'&&typeof window.loadChats==='function')window.loadChats();
      if(id==='alerts'&&typeof window.loadNotifications==='function')window.loadNotifications();
      return result;
    };
    fixedGo.__zyra560Wrapped=true;
    window.go=fixedGo;
  }
  // A navegação inferior continua a chamar a função global acima.
  document.addEventListener('click',function(ev){
    const control=ev.target.closest('.bottom button, .tabs button');
    if(!control)return;
    const code=control.getAttribute('onclick')||'';
    const match=code.match(/go\(['\"]([^'\"]+)['\"]/);
    if(match&&match[1]!=='pages')leavePageMode();
  },true);
  // O acesso às mensagens conserva o nome SMS solicitado na navegação.
  document.querySelectorAll('.bottom button[aria-label="Conversas"]').forEach(btn=>{
    btn.setAttribute('aria-label','SMS / Conversas');
    const label=btn.querySelector('small');if(label)label.textContent='SMS';
  });
  // O logótipo Z do cabeçalho e o Z inferior levam sempre ao Feed.
  document.querySelectorAll('.brand .logo,.zyraMini').forEach(el=>{
    el.setAttribute('aria-label','Início — Feed principal');
  });
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V560_NAV_FIX + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.60</title>', HTML, count=1)


# ZYRA V5.23.61 — alternância navegável entre identidade pessoal e Páginas.
_ZYRA_V561_IDENTITY_NAV = r"""
<style id="zyra-v52361-identity-navigation-style">
.zyra-identity-navigation{display:flex;flex-direction:column;gap:10px;margin:10px 0 14px;padding:13px;border:1px solid #60317a;border-radius:18px;background:linear-gradient(120deg,#241331,#171020)}
.zyra-identity-navigation-head{display:flex;align-items:center;gap:10px}.zyra-identity-navigation-head b{font-size:14px}.zyra-identity-navigation-head small{display:block;color:#c3afd2;font-size:11px;margin-top:2px}
.zyra-identity-navigation select{width:100%;min-height:43px;padding:9px 12px;border:1px solid #74428d;border-radius:12px;background:#2a1937;color:#fff}
.zyra-identity-navigation-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px}.zyra-identity-navigation-actions button{min-height:42px;border:1px solid #60317a;border-radius:12px;background:#2b1938;color:#f5eaff;font-weight:700;padding:8px}.zyra-identity-navigation-actions button.primary{background:linear-gradient(100deg,#801bff,#e52ac5);border:0}
.zyra-identity-navigation .zyra-identity-face{width:42px;height:42px;flex:0 0 42px;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:linear-gradient(135deg,#7d20ff,#e52bc5);font-weight:800}.zyra-identity-navigation .zyra-identity-face img{width:100%;height:100%;object-fit:cover}
body.zyra-light .zyra-identity-navigation{background:#fff;border-color:#dfcce9}body.zyra-light .zyra-identity-navigation-head small{color:#725d80}body.zyra-light .zyra-identity-navigation select{background:#f4eafa;color:#352044;border-color:#d8bde8}body.zyra-light .zyra-identity-navigation-actions button:not(.primary){background:#f4eafa;color:#352044}
@media(min-width:650px){.zyra-identity-navigation{max-width:100%}}
</style>
<script id="zyra-v52361-identity-navigation-script">
(function(){
 if(window.__zyraIdentityNavigation52361)return;window.__zyraIdentityNavigation52361=true;
 const $=id=>document.getElementById(id);
 function getOptions(){
   const src=$('zyraIdentitySelect');
   if(src)return Array.from(src.options).map(o=>({value:o.value,label:o.textContent}));
   return [{value:'0',label:'Conta pessoal'}];
 }
 function identityNavMarkup(){
   const active=window.zyraActivePageIdentity?.();
   const options=getOptions();
   const selected=String(active?.id||0);
   const user=window.currentUser||{};
   const face=active?.avatar?`<img src="${String(active.avatar).replace(/&/g,'&amp;').replace(/"/g,'&quot;')}" alt="">`:(active?.name||user.name||'Z').slice(0,1).toUpperCase();
   return `<div class="zyra-identity-navigation"><div class="zyra-identity-navigation-head"><span class="zyra-identity-face">${face}</span><span><b>Alternar identidade</b><small>${active?'A navegar como Página':'A navegar como perfil pessoal'}</small></span></div><select class="zyraIdentityNavigationSelect" aria-label="Escolher perfil ou Página">${options.map(o=>`<option value="${o.value}">${o.label.replace(/&/g,'&amp;').replace(/</g,'&lt;')}</option>`).join('')}</select><div class="zyra-identity-navigation-actions"><button type="button" data-identity-action="personal">Abrir perfil</button><button type="button" class="primary" data-identity-action="page">Abrir Página</button></div></div>`;
 }
 function renderNavigation(){
   const ids=['profile','menu','settings','zyraPageDetail530'];
   ids.forEach(id=>{
     const target=$(id);if(!target)return;
     let mount=target.querySelector(':scope > .zyraIdentityNavigationMount');
     if(!mount){mount=document.createElement('div');mount.className='zyraIdentityNavigationMount';mount.dataset.identityMount=id;
       if(id==='home'){
         const existing=$('zyraIdentityMount');if(existing&&existing.parentNode===target)existing.insertAdjacentElement('afterend',mount);
         else {const composer=target.querySelector('.composer');if(composer)composer.insertAdjacentElement('beforebegin',mount);else target.prepend(mount)}
       }else target.prepend(mount);
     }
     mount.innerHTML=identityNavMarkup();
     const sel=mount.querySelector('select');if(sel)sel.value=String(window.zyraActivePageIdentity?.()?.id||0);
     mount.querySelector('[data-identity-action="personal"]')?.addEventListener('click',()=>openPersonal());
     mount.querySelector('[data-identity-action="page"]')?.addEventListener('click',()=>openSelectedPage(mount));
     sel?.addEventListener('change',async()=>{const id=Number(sel.value)||0;await window.zyraSetPageIdentity?.(id);renderNavigation()});
   });
 }
 function selectedId(mount){return Number(mount?.querySelector('select')?.value||0)||0}
 function openPersonal(){
   document.body.classList.remove('zyra-page-open');
   const d=$('zyraPageDetail530');if(d)d.hidden=true;
   const dir=$('zyraPagesDirectory530');if(dir)dir.hidden=false;
   window.zyraSetPageIdentity?.(0);
   if(typeof window.go==='function')window.go('profile');
   window.scrollTo({top:0,behavior:'smooth'});
 }
 async function openSelectedPage(mount){
   const id=selectedId(mount);
   if(!id){if(typeof window.toast==='function')window.toast('Escolhe uma Página que administras.');return}
   await window.zyraSetPageIdentity?.(id);
   if(typeof window.openZYRAPageAdvanced52352==='function')await window.openZYRAPageAdvanced52352(id);
   else if(typeof window.toast==='function')window.toast('A abertura de Páginas ainda não está disponível.');
 }
 // Atualiza os seletores quando o utilizador entra, regressa ao Feed ou abre uma Página.
 const oldLoad=window.zyraLoadPageIdentities;
 if(typeof oldLoad==='function')window.zyraLoadPageIdentities=async function(){const r=await oldLoad.apply(this,arguments);renderNavigation();return r};
 const oldGo=window.go;
 if(typeof oldGo==='function')window.go=function(id){const r=oldGo.apply(this,arguments);if(['home','profile','menu','settings'].includes(id))setTimeout(renderNavigation,0);return r};
 const oldOpenPage=window.openZYRAPageAdvanced52352;
 if(typeof oldOpenPage==='function')window.openZYRAPageAdvanced52352=async function(){const r=await oldOpenPage.apply(this,arguments);setTimeout(renderNavigation,0);return r};
 document.addEventListener('DOMContentLoaded',()=>{setTimeout(renderNavigation,0);if(window.currentUser?.id)window.zyraLoadPageIdentities?.()});
 window.addEventListener('zyra:login',()=>setTimeout(renderNavigation,0));
 const observer=new MutationObserver(()=>{const d=$('zyraPageDetail530');if(d&&!d.hidden&&!d.querySelector('.zyraIdentityNavigationMount'))renderNavigation()});
 document.addEventListener('DOMContentLoaded',()=>{const d=$('zyraPageDetail530');if(d)observer.observe(d,{childList:true,subtree:true})});
 window.zyraRenderIdentityNavigation52361=renderNavigation;
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V561_IDENTITY_NAV + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.61</title>', HTML, count=1)
# V5.23.62 — correção robusta da navegação global e alternância visível no perfil de Página.
_ZYRA_V562_NAV_IDENTITY_FIX = r"""
<style id="zyra-v52362-navigation-fix">
/* A navegação inferior permanece utilizável mesmo dentro do perfil público de uma Página. */
body.zyra-page-open .bottom{display:flex!important;visibility:visible!important;pointer-events:auto!important;z-index:100!important}
body.zyra-page-open .bottom button{pointer-events:auto!important;touch-action:manipulation}
body.zyra-page-open .tabs{display:none!important}
.zyra-v562-page-switch{position:relative;z-index:3;margin:10px 12px 14px;padding:12px;border:1px solid #754096;border-radius:16px;background:linear-gradient(120deg,#241331,#171020);color:#fff}
.zyra-v562-page-switch b{display:block;font-size:14px;margin-bottom:8px}
.zyra-v562-page-switch select{width:100%;min-height:43px;padding:9px 12px;border:1px solid #74428d;border-radius:11px;background:#2a1937;color:#fff}
.zyra-v562-page-switch .actions{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:9px}
.zyra-v562-page-switch button{min-height:41px;border:1px solid #60317a;border-radius:11px;background:#2b1938;color:#fff;font-weight:700}
.zyra-v562-page-switch button.primary{background:linear-gradient(100deg,#801bff,#e52ac5);border:0}
body.zyra-light .zyra-v562-page-switch{background:#fff;color:#24152f;border-color:#dfcce9}
body.zyra-light .zyra-v562-page-switch select{background:#f4eafa;color:#352044}
/* Rótulos curtos e claros na navegação inferior. */
.bottom .navbtn[aria-label="Conversas"] small{font-size:11px}
</style>
<script id="zyra-v52362-navigation-fix-script">
(function(){
 if(window.__zyraV562Installed)return;window.__zyraV562Installed=true;
 const byId=id=>document.getElementById(id);
 function leavePage(){
   document.body.classList.remove('zyra-page-open');
   const detail=byId('zyraPageDetail530'),directory=byId('zyraPagesDirectory530');
   if(detail)detail.hidden=true;
   if(directory)directory.hidden=false;
 }
 function navigate(id,el){
   leavePage();
   if(typeof window.go==='function')window.go(id,el);
   else {
     document.querySelectorAll('.screen').forEach(x=>x.classList.toggle('active',x.id===id));
     if(id==='home')window.loadSocialFeed?.(true);
   }
   if(id==='home')Promise.resolve(window.loadSocialFeed?.(true)).catch(()=>{});
   if(id==='messages')Promise.resolve(window.loadChats?.()).catch(()=>{});
   if(id==='alerts')Promise.resolve(window.loadNotifications?.()).catch(()=>{});
   window.scrollTo({top:0,behavior:'smooth'});
 }
 // Delegação em captura: funciona mesmo se um handler antigo estiver a interceptar os toques.
 document.addEventListener('click',function(ev){
   const logo=ev.target.closest('.brand .logo');
   if(logo){ev.preventDefault();ev.stopPropagation();ev.stopImmediatePropagation?.();navigate('home',logo);return;}
   const control=ev.target.closest('.bottom [data-screen], .tabs [data-screen]');
   if(!control)return;
   const id=control.getAttribute('data-screen');
   if(!id)return;
   ev.preventDefault();ev.stopPropagation();ev.stopImmediatePropagation?.();
   navigate(id,control);
 },true);
 // Torna o seletor de identidade visível dentro do próprio perfil público da Página.
 function identityOptions(){
   const src=byId('zyraIdentitySelect');
   if(src)return Array.from(src.options).map(o=>({value:String(o.value),label:o.textContent}));
   return [{value:'0',label:'Conta pessoal'}];
 }
 function selectedPageId(){return Number(window.zyraActivePageIdentity?.()?.id||0)||0}
 function renderPageSwitcher(){
   const detail=byId('zyraPageDetail530');
   if(!detail||detail.hidden||!document.body.classList.contains('zyra-page-open'))return;
   let panel=byId('zyraV562PageSwitcher');
   if(!panel){panel=document.createElement('div');panel.id='zyraV562PageSwitcher';panel.className='zyra-v562-page-switch';detail.insertBefore(panel,detail.firstChild)}
   const options=identityOptions();
   const active=selectedPageId();
   panel.innerHTML='<b>Alternar entre perfil e Página</b><select aria-label="Escolher identidade">'+options.map(o=>'<option value="'+String(o.value).replace(/"/g,'&quot;')+'">'+String(o.label).replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</option>').join('')+'</select><div class="actions"><button type="button" data-v562="personal">Abrir perfil pessoal</button><button type="button" class="primary" data-v562="page">Abrir Página</button></div>';
   const select=panel.querySelector('select');select.value=String(active);
   panel.querySelector('[data-v562="personal"]').onclick=async()=>{
     await window.zyraSetPageIdentity?.(0);navigate('profile');
   };
   panel.querySelector('[data-v562="page"]').onclick=async()=>{
     const id=Number(select.value)||0;
     if(!id){window.toast?.('Escolhe uma Página que administras.');return;}
     await window.zyraSetPageIdentity?.(id);
     if(typeof window.openZYRAPageAdvanced52352==='function')await window.openZYRAPageAdvanced52352(id);
     setTimeout(renderPageSwitcher,0);
   };
   select.onchange=async()=>{const id=Number(select.value)||0;await window.zyraSetPageIdentity?.(id);};
 }
 const oldOpen=window.openZYRAPageAdvanced52352;
 if(typeof oldOpen==='function'&&!oldOpen.__zyraV562Wrapped){
   const wrapped=async function(){const result=await oldOpen.apply(this,arguments);setTimeout(renderPageSwitcher,0);return result};
   wrapped.__zyraV562Wrapped=true;window.openZYRAPageAdvanced52352=wrapped;
 }
 const oldClose=window.closeZYRAPageAdvanced52352;
 if(typeof oldClose==='function')window.closeZYRAPageAdvanced52352=function(){leavePage();return oldClose.apply(this,arguments)};
 const detail=byId('zyraPageDetail530');
 if(detail&&typeof MutationObserver!=='undefined')new MutationObserver(()=>setTimeout(renderPageSwitcher,0)).observe(detail,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden']});
 document.addEventListener('DOMContentLoaded',()=>setTimeout(renderPageSwitcher,50));
 window.addEventListener('zyra:login',()=>setTimeout(()=>{window.zyraLoadPageIdentities?.();renderPageSwitcher()},50));
 // Corrige o texto do botão de mensagens e adiciona acesso visível às notificações no rodapé.
 const msg=document.querySelector('.bottom [data-screen="messages"]');
 if(msg){msg.setAttribute('aria-label','SMS');const small=msg.querySelector('small');if(small)small.textContent='SMS';}
 const bottom=document.querySelector('.bottom');
 if(bottom&&!bottom.querySelector('[data-screen="alerts"]')){
   const alerts=document.createElement('button');alerts.className='navbtn';alerts.setAttribute('data-screen','alerts');alerts.setAttribute('aria-label','Notificações');
   alerts.innerHTML='<svg class="svgicon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/></svg><small>Notificações</small>';
   const profile=bottom.querySelector('[data-screen="profile"]');bottom.insertBefore(alerts,profile||null);
 }
 // Identificador de versão visível para confirmar que o Railway serviu este ficheiro.
 document.documentElement.setAttribute('data-zyra-build','5.23.62');
 const buildBadge=byId('dbStatus');if(buildBadge)buildBadge.textContent='ZYRA · V5.23.62';
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V562_NAV_IDENTITY_FIX + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.62</title>', HTML, count=1)



# ZYRA V5.23.63 — experiência de Feed refinada e alternância compacta, apenas para gestores de Páginas.
_ZYRA_V563_FEED_IDENTITY = r"""
<style id="zyra-v52363-modern-feed">
/* Remove os cartões grandes duplicados: a alternância passa a viver na barra de navegação. */
#zyraIdentityMount,.zyraIdentityNavigationMount,#zyraV562PageSwitcher,.zyra-identity-navigation,.zyra-v562-page-switch{display:none!important}
.zyraIdentityTab{position:relative;min-width:58px;max-width:76px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:5px 3px;border:0;background:transparent;color:#e8d5f4;font-size:10px;font-weight:650}
.zyraIdentityTab .zyraIdentityTabFace{width:29px;height:29px;border-radius:50%;display:grid;place-items:center;overflow:hidden;border:2px solid #bd48ff;background:linear-gradient(135deg,#7620ff,#e52bc5);font-size:13px;font-weight:850;box-shadow:0 0 12px #a52cff55}
.zyraIdentityTab img{width:100%;height:100%;object-fit:cover}
.zyraIdentityTab.active{color:#f16ae5}.zyraIdentityTab.active:after{content:'';position:absolute;bottom:-7px;left:18%;right:18%;height:3px;border-radius:8px;background:linear-gradient(90deg,#8b20ff,#ed35c7)}
.zyraIdentityPopover{position:fixed;z-index:120;left:12px;right:12px;top:calc(env(safe-area-inset-top) + 142px);max-width:520px;margin:0 auto;padding:14px;border:1px solid #8b42ad;border-radius:20px;background:linear-gradient(145deg,#21122f,#100a19);box-shadow:0 18px 55px #000c;color:#fff;display:none}
.zyraIdentityPopover.open{display:block}.zyraIdentityPopover h3{margin:0 0 4px;font-size:16px}.zyraIdentityPopover p{margin:0 0 12px;color:#c6b2d4;font-size:12px}
.zyraIdentityChoice{display:flex;align-items:center;gap:10px;width:100%;padding:10px;margin:6px 0;border:1px solid #4d315e;border-radius:14px;background:#241630;color:#fff;text-align:left}
.zyraIdentityChoice.selected{border-color:#d44dff;background:linear-gradient(100deg,#40165d,#291431)}
.zyraIdentityChoice .face{width:38px;height:38px;flex:0 0 38px;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:linear-gradient(135deg,#7620ff,#e52bc5);font-weight:800}
.zyraIdentityChoice .face img{width:100%;height:100%;object-fit:cover}.zyraIdentityChoice .detail{min-width:0;flex:1}.zyraIdentityChoice small{display:block;color:#c7b2d4;font-size:11px;margin-top:2px}.zyraIdentityChoice .check{color:#f06be5;font-size:18px}
.zyraIdentityPopover .manage-hint{padding:9px 10px;margin-top:8px;border-radius:12px;background:#ffffff09;color:#bdaaca;font-size:11px}
/* Feed: cartões mais limpos, melhor hierarquia, mídia sem molduras antigas e CTA de Página. */
.post{border:1px solid #3e2850;border-radius:19px;background:linear-gradient(155deg,#1b1126,#100a18 72%);box-shadow:0 8px 24px #0005;margin:9px 0 17px}
.posthead{padding:14px 14px 10px}.posthead .avatar{width:43px;height:43px;flex-basis:43px;border:1.5px solid #b44bfa}.posthead b{font-size:14px;letter-spacing:.05px}.posthead .muted{font-size:11px;color:#b9a6c8}
.posttext{font-size:15px;line-height:1.55;padding:2px 15px 13px}.postimg{min-height:0;max-height:560px;object-fit:cover;background:#160d20}.postplaceholder{height:210px;font-size:18px;background:radial-gradient(circle at 25% 20%,#7033a0,#1b1028 70%)}
.zyra-page-follow-row{display:flex;align-items:center;gap:8px;padding:0 14px 11px;margin-top:-1px}.zyra-page-follow-row .page-follow-meta{flex:1;min-width:0;color:#bba9c9;font-size:11px}.zyra-page-follow-row button{border:1px solid #9b3fe0;border-radius:999px;padding:7px 13px;background:linear-gradient(100deg,#7620ff,#d82ac6);color:white;font-size:12px;font-weight:750;white-space:nowrap}.zyra-page-follow-row button.following{background:#2b1d37;border-color:#59416b;color:#e3d4ee}
.zyra-page-post-mark{display:inline-flex;vertical-align:middle;margin-left:6px;font-size:10px;padding:3px 7px;border-radius:99px;background:#51236d;color:#e7c9ff;border:1px solid #78419a}
.zyra-engagement{padding:8px 14px;color:#bdaaca;font-size:12px}.postactions{padding:8px 7px;border-top:1px solid #33203f}.postactions button{min-height:38px;border-radius:10px;font-weight:650}.postactions button:active{background:#ffffff12}
#home .stories{padding-top:5px;padding-bottom:15px}#home .composer{border-radius:22px;background:#171020;border-color:#382448;box-shadow:0 5px 18px #0003}
@media(max-width:420px){.zyraIdentityTab{min-width:48px;font-size:9px}.zyraIdentityTab .zyraIdentityTabFace{width:27px;height:27px}.zyraIdentityPopover{top:calc(env(safe-area-inset-top) + 135px)}}
</style>
<script id="zyra-v52363-modern-feed-script">
(function(){
 if(window.__zyraV563Installed)return;window.__zyraV563Installed=true;
 const $=id=>document.getElementById(id);
 let pages=[],activeId=0,pop=null,tab=null;
 const safe=s=>String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const activePage=()=>pages.find(p=>Number(p.id)===activeId)||null;
 function face(p){return p?.avatar?'<img src="'+safe(p.avatar)+'" alt="">':safe((p?.name||window.currentUser?.name||'Z').slice(0,1).toUpperCase())}
 function close(){if(pop)pop.classList.remove('open')}
 function open(){if(!pop)return;renderPopover();pop.classList.toggle('open')}
 function renderPopover(){
   if(!pop)return;
   const personal=window.currentUser||{};
   const active=activePage();
   pop.innerHTML='<h3>Identidade da ZYRA</h3><p>Escolhe como queres aparecer ao publicar e interagir.</p>'+
    '<button class="zyraIdentityChoice '+(!active?'selected':'')+'" data-choice="0"><span class="face">'+face({name:personal.name,avatar:personal.avatar})+'</span><span class="detail"><b>'+safe(personal.name||'Perfil pessoal')+'</b><small>Conta pessoal</small></span><span class="check">'+(!active?'✓':'')+'</span></button>'+
    pages.map(p=>'<button class="zyraIdentityChoice '+(Number(p.id)===activeId?'selected':'')+'" data-choice="'+Number(p.id)+'"><span class="face">'+face(p)+'</span><span class="detail"><b>'+safe(p.name)+'</b><small>'+safe(p.role==='admin'?'Administras esta Página':'És editor desta Página')+' · '+Number(p.followers||0)+' seguidores</small></span><span class="check">'+(Number(p.id)===activeId?'✓':'')+'</span></button>').join('')+
    '<div class="manage-hint">Apenas Páginas que administras ou onde és editor aparecem aqui.</div>';
   pop.querySelectorAll('[data-choice]').forEach(btn=>btn.addEventListener('click',async()=>{
     const id=Number(btn.dataset.choice)||0;
     await window.zyraSetPageIdentity?.(id);activeId=id;renderTab();renderPopover();close();
     if(id){const page=pages.find(p=>Number(p.id)===id);if(page&&typeof window.openZYRAPageAdvanced52352==='function')await window.openZYRAPageAdvanced52352(id);}
     else if(typeof window.go==='function')window.go('home');
   }));
 }
 function renderTab(){
   const nav=document.querySelector('.tabs');if(!nav)return;
   if(!pages.length){tab?.remove();tab=null;close();return;}
   if(!tab){tab=document.createElement('button');tab.type='button';tab.className='zyraIdentityTab';tab.setAttribute('aria-label','Alternar perfil e Páginas');nav.appendChild(tab);tab.addEventListener('click',open)}
   const active=activePage();tab.innerHTML='<span class="zyraIdentityTabFace">'+face(active||window.currentUser)+'</span><span>Identidade</span>';
   tab.title=active?'A utilizar '+active.name:'A utilizar o perfil pessoal';
 }
 async function load(){
   if(!window.currentUser?.id){pages=[];activeId=0;renderTab();return}
   try{const result=await window.socialRequest('/api/social/pages/mine');pages=Array.isArray(result.pages)?result.pages:[];}catch(e){pages=[]}
   activeId=Number(localStorage.getItem('zyra_active_page_id')||0)||0;
   if(activeId&&!pages.some(p=>Number(p.id)===activeId)){activeId=0;localStorage.removeItem('zyra_active_page_id');await window.zyraSetPageIdentity?.(0)}
   renderTab();
 }
 function mount(){
   const build=$('dbStatus');if(build)build.textContent='ZYRA · V5.23.63';
   if(!pop){pop=document.createElement('div');pop.className='zyraIdentityPopover';pop.id='zyraIdentityPopover';document.body.appendChild(pop);document.addEventListener('click',e=>{if(pop?.classList.contains('open')&&!pop.contains(e.target)&&!tab?.contains(e.target))close()})}
   renderTab();
 }
 // Keep the original data/API permission checks; only replace the oversized visual selectors.
 const oldLoad=window.zyraLoadPageIdentities;
 window.zyraLoadPageIdentities=async function(){if(typeof oldLoad==='function')await oldLoad.apply(this,arguments);await load();return pages};
 const oldSet=window.zyraSetPageIdentity;
 window.zyraSetPageIdentity=async function(id){id=Number(id)||0;if(id&&!pages.some(p=>Number(p.id)===id)){await load();if(!pages.some(p=>Number(p.id)===id)){window.toast?.('Não tens permissões para gerir esta Página.');return false}}
   if(typeof oldSet==='function')await oldSet.call(this,id);activeId=id;if(id)localStorage.setItem('zyra_active_page_id',String(id));else localStorage.removeItem('zyra_active_page_id');renderTab();return true};
 // The original selector must not be visible on the Feed; it is retained only as legacy state.
 document.addEventListener('DOMContentLoaded',()=>{mount();load()});
 window.addEventListener('zyra:login',()=>setTimeout(load,40));
 const oldEnter=window.enterZYRA;if(typeof oldEnter==='function'&&!oldEnter.__v563){const wrapped=async function(){const r=await oldEnter.apply(this,arguments);await load();return r};wrapped.__v563=true;window.enterZYRA=wrapped}
 // Page follow controls are rendered on posts only for visitors who do not follow and are not managers.
 const oldCard=window.socialPostCard;
 if(typeof oldCard==='function'&&!oldCard.__v563){const wrapped=function(p){let html=oldCard.apply(this,arguments);if(p?.is_page_post&&!p.page_following&&!p.page_is_admin){const row='<div class="zyra-page-follow-row"><span class="page-follow-meta">'+Number(p.page_followers||0)+' seguidores</span><button type="button" data-page-follow="'+Number(p.page_id)+'">＋ Seguir Página</button></div>';html=html.replace('</div><p class="posttext">','</div>'+row+'<p class="posttext">');}else if(p?.is_page_post){html=html.replace('</div><p class="posttext">','</div><div class="zyra-page-follow-row"><span class="page-follow-meta">'+Number(p.page_followers||0)+' seguidores · Página</span></div><p class="posttext">')}return html};wrapped.__v563=true;window.socialPostCard=wrapped}
 document.addEventListener('click',async e=>{const btn=e.target.closest('[data-page-follow]');if(!btn)return;e.preventDefault();e.stopPropagation();const id=Number(btn.dataset.pageFollow);btn.disabled=true;try{await window.socialRequest('/api/social/pages/follow','POST',{page_id:id});btn.classList.add('following');btn.textContent='✓ A seguir';const meta=btn.parentElement?.querySelector('.page-follow-meta');if(meta){const n=Number((meta.textContent.match(/\d+/)||[0])[0])+1;meta.textContent=n+' seguidores'}btn.removeAttribute('data-page-follow');window.toast?.('Agora segues esta Página.')}catch(err){btn.disabled=false;window.toast?.(err.message||'Não foi possível seguir a Página.')}} ,true);
 // On successful follow, the server remains the source of truth; no optimistic page identity is granted.
 window.zyraRefreshCompactIdentity=load;
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V563_FEED_IDENTITY + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.64</title>', HTML, count=1)

# ZYRA V5.23.64 — seletor compacto no cabeçalho e sincronização fiável do avatar.
_ZYRA_V564_HEADER_IDENTITY = r"""
<style id="zyra-v52364-header-identity-style">
.topactions{align-items:center;gap:7px}
.zyraIdentityTab{width:43px!important;height:43px!important;min-width:43px!important;max-width:43px!important;flex:0 0 43px!important;padding:3px!important;border:1px solid #a94be0!important;border-radius:50%!important;background:#251333!important;display:none;align-items:center;justify-content:center;box-shadow:0 0 13px #a52cff30!important}
.zyraIdentityTab .zyraIdentityTabFace{width:35px!important;height:35px!important;border:2px solid #d35aff!important;font-size:14px!important}
.zyraIdentityTab>span:last-child{display:none!important}
.zyraIdentityPopover{position:fixed!important;z-index:120!important;top:calc(env(safe-area-inset-top) + 112px)!important;right:12px!important;left:auto!important;width:min(340px,calc(100vw - 24px))!important;max-height:min(70vh,520px)!important;overflow:auto!important;padding:14px!important;border:1px solid #754096!important;border-radius:20px!important;background:rgba(25,14,36,.98)!important;box-shadow:0 15px 45px #000b!important;backdrop-filter:blur(18px)}
.zyraIdentityPopover h3{margin:2px 3px 5px;font-size:16px}.zyraIdentityPopover>p{margin:0 3px 12px;color:#bdaaca;font-size:12px;line-height:1.4}
.zyraIdentityChoice{width:100%;display:flex;align-items:center;gap:10px;padding:10px;margin:5px 0;border:1px solid #49305b;border-radius:15px;background:#21152e;color:#fff;text-align:left}
.zyraIdentityChoice.selected{border-color:#d04cff;background:#382047}.zyraIdentityChoice .face{width:42px;height:42px;flex:0 0 42px;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:linear-gradient(135deg,#7620ff,#e52bc5);font-weight:800}.zyraIdentityChoice .face img{width:100%;height:100%;object-fit:cover}.zyraIdentityChoice .detail{min-width:0;flex:1}.zyraIdentityChoice .detail b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:13px}.zyraIdentityChoice small{display:block;color:#c7b2d4;font-size:11px;margin-top:3px}.zyraIdentityChoice .check{color:#f06be5;font-size:18px}
.zyraIdentityPopover .manage-hint{padding:9px 10px;margin-top:8px;border-radius:12px;background:#ffffff09;color:#bdaaca;font-size:11px}
body.zyra-light .zyraIdentityPopover{background:rgba(255,255,255,.98)!important;color:#24152f;border-color:#dfcce9!important}body.zyra-light .zyraIdentityChoice{background:#faf6fc;color:#24152f;border-color:#e5d8ed}body.zyra-light .zyraIdentityChoice.selected{background:#f1e2fa;border-color:#bc75dc}body.zyra-light .zyraIdentityChoice small,body.zyra-light .zyraIdentityPopover>p{color:#725d80}
@media(max-width:390px){.topactions{gap:5px}.topactions .round{width:40px;height:40px}.zyraIdentityTab{width:40px!important;height:40px!important;min-width:40px!important;max-width:40px!important;flex-basis:40px!important}.zyraIdentityTab .zyraIdentityTabFace{width:33px!important;height:33px!important}}
</style>
<script id="zyra-v52364-header-identity-script">
(function(){
 if(window.__zyraV564HeaderInstalled)return;window.__zyraV564HeaderInstalled=true;
 const $=id=>document.getElementById(id),safe=s=>String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 let pages=[],activeId=Number(localStorage.getItem('zyra_active_page_id')||0)||0,tab=null,pop=null,profileAvatar='';
 const activePage=()=>pages.find(p=>Number(p.id)===activeId)||null;
 function personalAvatar(){return profileAvatar||window.currentUser?.avatar||window.data?.avatar||''}
 function face(p){const av=p?.avatar||(p===window.currentUser?personalAvatar():'');return av?'<img src="'+safe(av)+'" alt="">':safe((p?.name||window.currentUser?.name||'Z').slice(0,1).toUpperCase())}
 function close(){pop?.classList.remove('open')}
 function renderTab(){
   const host=document.querySelector('.topactions');if(!host)return;
   // Remove the older, space-consuming selector from the six-icon navigation row.
   document.querySelectorAll('.tabs .zyraIdentityTab').forEach(x=>x.remove());
   if(!pages.length){tab?.remove();tab=null;close();return}
   if(!tab||!tab.isConnected){tab=document.createElement('button');tab.type='button';tab.className='zyraIdentityTab';tab.setAttribute('aria-label','Alternar entre perfil e Páginas');tab.title='Alternar identidade';tab.addEventListener('click',toggle);host.insertBefore(tab,host.firstChild)}
   const a=activePage();tab.style.display='inline-flex';tab.innerHTML='<span class="zyraIdentityTabFace">'+face(a||window.currentUser)+'</span>';tab.title=a?'A utilizar '+a.name:'A utilizar o perfil pessoal';
 }
 function renderPop(){if(!pop)return;const u=window.currentUser||{},a=activePage();
   pop.innerHTML='<h3>Alternar identidade</h3><p>Escolhe se queres navegar e interagir como perfil pessoal ou como uma das tuas Páginas.</p>'+ 
   '<button class="zyraIdentityChoice '+(!a?'selected':'')+'" data-choice="0"><span class="face">'+face(u)+'</span><span class="detail"><b>'+safe(u.name||'Perfil pessoal')+'</b><small>Conta pessoal</small></span><span class="check">'+(!a?'✓':'')+'</span></button>'+ 
   pages.map(p=>'<button class="zyraIdentityChoice '+(Number(p.id)===activeId?'selected':'')+'" data-choice="'+Number(p.id)+'"><span class="face">'+face(p)+'</span><span class="detail"><b>'+safe(p.name)+'</b><small>'+(p.role==='admin'?'Administras esta Página':'Tens acesso de editor')+' · '+Number(p.followers||0)+' seguidores</small></span><span class="check">'+(Number(p.id)===activeId?'✓':'')+'</span></button>').join('')+
   '<div class="manage-hint">Só aparecem Páginas que criaste, administras ou onde tens permissão de editor.</div>';
   pop.querySelectorAll('[data-choice]').forEach(b=>b.addEventListener('click',async()=>{const id=Number(b.dataset.choice)||0;const ok=await window.zyraSetPageIdentity?.(id);if(ok===false)return;activeId=id;if(id){const p=pages.find(x=>Number(x.id)===id);if(p&&typeof window.openZYRAPageAdvanced52352==='function')await window.openZYRAPageAdvanced52352(id)}else{document.body.classList.remove('zyra-page-open');const d=$('zyraPageDetail530'),dir=$('zyraPagesDirectory530');if(d)d.hidden=true;if(dir)dir.hidden=false;if(typeof window.go==='function')window.go('profile')}renderTab();close()}));
 }
 function toggle(){if(!pop){pop=document.createElement('div');pop.className='zyraIdentityPopover';pop.id='zyraIdentityPopover';document.body.appendChild(pop);document.addEventListener('click',e=>{if(pop?.classList.contains('open')&&!pop.contains(e.target)&&!tab?.contains(e.target))close()})}renderPop();pop.classList.toggle('open')}
 async function loadPages(){
   if(!window.currentUser?.id){pages=[];renderTab();return}
   try{const r=await window.socialRequest('/api/social/pages/mine');pages=Array.isArray(r.pages)?r.pages:[];}catch(e){pages=[]}
   if(activeId&&!pages.some(p=>Number(p.id)===activeId)){activeId=0;localStorage.removeItem('zyra_active_page_id');await window.zyraSetPageIdentity?.(0)}
   renderTab();
 }
 async function loadAvatar(){
   const id=Number(window.currentUser?.id||0);if(!id)return;
   try{const r=await window.socialRequest('/api/social/profile?user_id='+id);const p=r?.profile||{};profileAvatar=p.avatar||p.photo||p.profile_photo||'';if(profileAvatar){window.currentUser.avatar=profileAvatar;if(window.data)window.data.avatar=profileAvatar;}}
   catch(e){profileAvatar=window.data?.avatar||window.currentUser?.avatar||''}
   syncAvatar();
 }
 function syncAvatar(){
   const u=window.currentUser||{},av=personalAvatar(),initial=(u.name||'Z').slice(0,1).toUpperCase();
   const mini=$('miniAvatar');if(mini)mini.innerHTML=av?'<img src="'+safe(av)+'" alt="Fotografia do perfil">':initial;
   const ownProfile=$('profileAvatar');if(ownProfile)ownProfile.innerHTML=av?'<img src="'+safe(av)+'" alt="Fotografia do perfil">':initial;
   document.querySelectorAll('.own-note .note-avatar').forEach(x=>x.innerHTML=av?'<img src="'+safe(av)+'" alt="">':initial);
   if(!activePage()&&tab)tab.innerHTML='<span class="zyraIdentityTabFace">'+face(u)+'</span>';
 }
 // Keep avatar synced after profile updates and after any app view re-render.
 const req=window.socialRequest;if(typeof req==='function'&&!req.__v564AvatarWatch){const wrapped=async function(url){const result=await req.apply(this,arguments);if(typeof url==='string'&&(/profile|account|user-state/.test(url))){setTimeout(()=>{loadAvatar();},80)}return result};wrapped.__v564AvatarWatch=true;window.socialRequest=wrapped}
 const oldEnter=window.enterZYRA;if(typeof oldEnter==='function'&&!oldEnter.__v564Wrapped){const wrapped=async function(){const r=await oldEnter.apply(this,arguments);await Promise.all([loadPages(),loadAvatar()]);return r};wrapped.__v564Wrapped=true;window.enterZYRA=wrapped}
 window.addEventListener('zyra:login',()=>{loadPages();loadAvatar()});
 document.addEventListener('DOMContentLoaded',()=>{if(window.currentUser?.id){loadPages();loadAvatar()}});
 // Profile editor may update the global state without a network wrapper; refresh on returning to profile/feed.
 const oldGo=window.go;if(typeof oldGo==='function'&&!oldGo.__v564Wrapped){const wrapped=function(id){const r=oldGo.apply(this,arguments);if(id==='profile'||id==='home'){syncAvatar();setTimeout(loadAvatar,120)}return r};wrapped.__v564Wrapped=true;window.go=wrapped}
 window.zyraRefreshCompactIdentity=loadPages;
 // Retry briefly after authentication; this also covers login flows that do not dispatch custom events.
 let tries=0;const timer=setInterval(()=>{if(window.currentUser?.id){loadPages();loadAvatar();if(++tries>=5)clearInterval(timer)}else if(++tries>=30)clearInterval(timer)},500);
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V564_HEADER_IDENTITY + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.64</title>', HTML, count=1)


# ZYRA V5.23.65 — correção pontual: identidade visível, avatar nos dois ecrãs e Z como único Início.
_ZYRA_V565_FINAL_FIX = r"""
<style id="zyra-v565-final-fix">
/* O seletor compacto fica visível apenas quando há Páginas administradas. */
.topactions .zyraIdentityTab{display:inline-flex!important;visibility:visible!important;opacity:1!important;width:42px!important;height:42px!important;min-width:42px!important;max-width:42px!important;flex:0 0 42px!important;padding:3px!important;border:1px solid #a94be0!important;border-radius:50%!important;background:#251333!important;align-items:center!important;justify-content:center!important;box-shadow:0 0 13px #a52cff30!important}
.topactions .zyraIdentityTab .zyraIdentityTabFace{display:grid!important;width:34px!important;height:34px!important;border:2px solid #d35aff!important;border-radius:50%!important;overflow:hidden!important}
.topactions .zyraIdentityTab .zyraIdentityTabFace img{width:100%;height:100%;object-fit:cover}
.topactions .zyraIdentityTab>span:last-child{display:none!important}
.zyraIdentityPopover{z-index:999!important;top:calc(env(safe-area-inset-top) + 105px)!important}
/* O Z inferior é o único atalho Início; remove a casa duplicada da navegação superior. */
.tabs [data-screen="home"]{display:none!important}
/* Mantém a fotografia em todos os pontos do próprio perfil. */
#profileAvatar img,#miniAvatar img{display:block!important;width:100%!important;height:100%!important;object-fit:cover!important;border-radius:50%!important}
#profileAvatar{padding:0!important;overflow:hidden!important}
@media(max-width:390px){.topactions{gap:5px!important}.topactions .zyraIdentityTab{width:38px!important;height:38px!important;min-width:38px!important;max-width:38px!important;flex-basis:38px!important}.topactions .zyraIdentityTab .zyraIdentityTabFace{width:31px!important;height:31px!important}}
</style>
<script id="zyra-v565-final-fix-script">
(function(){
 if(window.__zyraV565FinalFix)return;window.__zyraV565FinalFix=true;
 const $=id=>document.getElementById(id);
 const safe=s=>String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 let avatar='',pages=[],active=Number(localStorage.getItem('zyra_active_page_id')||0)||0;
 function paintAvatar(){
   const u=window.currentUser||{},src=avatar||u.avatar||window.data?.avatar||'';
   const initial=safe((u.name||'Z').slice(0,1).toUpperCase());
   ['miniAvatar','profileAvatar'].forEach(id=>{const el=$(id);if(!el)return;el.innerHTML=src?'<img src="'+safe(src)+'" alt="Fotografia do perfil">':initial;});
   document.querySelectorAll('.own-note .note-avatar').forEach(el=>{el.innerHTML=src?'<img src="'+safe(src)+'" alt="">':initial});
   document.querySelectorAll('#profileAvatar img,#miniAvatar img').forEach(im=>im.addEventListener('error',()=>{im.parentElement.textContent=initial},{once:true}));
 }
 async function loadAvatar(){
   const id=Number(window.currentUser?.id||0);if(!id)return;
   try{
     // O endpoint da ZYRA usa o parâmetro id (não user_id).
     const r=await window.socialRequest('/api/social/profile?id='+encodeURIComponent(id));
     const p=r?.profile||{};
     avatar=p.avatar||p.photo||p.profile_photo||'';
     if(avatar){window.currentUser.avatar=avatar;if(window.data)window.data.avatar=avatar;}
   }catch(e){avatar=window.data?.avatar||window.currentUser?.avatar||'';}
   paintAvatar();
 }
 function ensureTab(){
   const host=document.querySelector('.topactions');if(!host)return;
   let tab=host.querySelector('.zyraIdentityTab');
   if(!pages.length){tab?.remove();return;}
   if(!tab){tab=document.createElement('button');tab.type='button';tab.className='zyraIdentityTab';tab.setAttribute('aria-label','Alternar entre perfil e Páginas');tab.title='Alternar identidade';host.insertBefore(tab,host.firstChild);tab.addEventListener('click',toggle)}
   const pg=pages.find(p=>Number(p.id)===active),u=window.currentUser||{};
   const src=pg?.avatar||(pg? '' : (avatar||u.avatar||''));
   const label=pg?.name||u.name||'Perfil pessoal';
   tab.innerHTML='<span class="zyraIdentityTabFace">'+(src?'<img src="'+safe(src)+'" alt="">':safe(label.slice(0,1).toUpperCase()))+'</span>';
   tab.title='A utilizar '+label;
 }
 let pop=null;
 function toggle(){
   if(!pop){pop=document.createElement('div');pop.className='zyraIdentityPopover';pop.id='zyraIdentityPopover';document.body.appendChild(pop);document.addEventListener('click',e=>{const t=document.querySelector('.topactions .zyraIdentityTab');if(pop?.classList.contains('open')&&!pop.contains(e.target)&&!t?.contains(e.target))pop.classList.remove('open')});}
   const u=window.currentUser||{};
   const choice=(id,name,av,sub)=>'<button type="button" class="zyraIdentityChoice '+(active===id?'selected':'')+'" data-id="'+id+'"><span class="face">'+(av?'<img src="'+safe(av)+'" alt="">':safe((name||'Z').slice(0,1).toUpperCase()))+'</span><span class="detail"><b>'+safe(name)+'</b><small>'+safe(sub)+'</small></span><span class="check">'+(active===id?'✓':'')+'</span></button>';
   pop.innerHTML='<h3>Alternar identidade</h3><p>Escolhe se queres navegar como perfil pessoal ou como uma Página que administras.</p>'+choice(0,u.name||'Perfil pessoal',avatar||u.avatar||'','Conta pessoal')+pages.map(p=>choice(Number(p.id),p.name,p.avatar||'',p.role==='admin'?'Administras esta Página':'És editor desta Página')).join('');
   pop.querySelectorAll('[data-id]').forEach(b=>b.addEventListener('click',async()=>{
     const id=Number(b.dataset.id)||0;
     try{const result=await window.zyraSetPageIdentity?.(id);if(result===false)return;}catch(e){window.toast?.(e.message||'Não foi possível trocar de identidade.');return;}
     active=id;localStorage.setItem('zyra_active_page_id',String(id));
     if(id){const pg=pages.find(p=>Number(p.id)===id);if(pg&&typeof window.openZYRAPageAdvanced52352==='function')await window.openZYRAPageAdvanced52352(id);}
     else{document.body.classList.remove('zyra-page-open');const detail=$('zyraPageDetail530');if(detail)detail.hidden=true;if(typeof window.go==='function')window.go('profile');}
     ensureTab();pop?.classList.remove('open');
   }));
   pop.classList.toggle('open');
 }
 async function loadPages(){
   if(!window.currentUser?.id){pages=[];ensureTab();return;}
   try{const r=await window.socialRequest('/api/social/pages/mine');pages=Array.isArray(r.pages)?r.pages:[];}catch(e){pages=[];}
   if(active&&!pages.some(p=>Number(p.id)===active)){active=0;localStorage.removeItem('zyra_active_page_id');await window.zyraSetPageIdentity?.(0);}
   ensureTab();
 }
 // Sincroniza depois do carregamento e após a função original renderizar o perfil.
 const oldRender=window.renderProfile;
 if(typeof oldRender==='function'&&!oldRender.__v565Wrapped){const wrapped=function(){const r=oldRender.apply(this,arguments);setTimeout(paintAvatar,0);setTimeout(loadAvatar,100);return r};wrapped.__v565Wrapped=true;window.renderProfile=wrapped;}
 const oldGo=window.go;
 if(typeof oldGo==='function'&&!oldGo.__v565Wrapped){const wrapped=function(id){const r=oldGo.apply(this,arguments);if(id==='profile'||id==='home'){setTimeout(paintAvatar,0);setTimeout(loadAvatar,120)}return r};wrapped.__v565Wrapped=true;window.go=wrapped;}
 const oldEnter=window.enterZYRA;
 if(typeof oldEnter==='function'&&!oldEnter.__v565Wrapped){const wrapped=async function(){const r=await oldEnter.apply(this,arguments);await Promise.all([loadPages(),loadAvatar()]);return r};wrapped.__v565Wrapped=true;window.enterZYRA=wrapped;}
 window.addEventListener('zyra:login',()=>{loadPages();loadAvatar()});
 document.addEventListener('DOMContentLoaded',()=>{document.querySelectorAll('.tabs [data-screen="home"]').forEach(x=>x.remove());if(window.currentUser?.id){loadPages();loadAvatar();}});
 let n=0;const retry=setInterval(()=>{if(window.currentUser?.id){loadPages();loadAvatar();if(++n>=6)clearInterval(retry)}else if(++n>=30)clearInterval(retry)},500);
 // Corrige a etiqueta de build que antes continuava presa na V5.23.63.
 document.documentElement.setAttribute('data-zyra-build','5.23.65');
 const badge=$('dbStatus');if(badge)badge.textContent='ZYRA · V5.23.65';
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V565_FINAL_FIX + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.65</title>', HTML, count=1)



# ZYRA V5.23.66 — fonte única e autoritativa para nome e fotografia do perfil.
_ZYRA_V566_AVATAR_SOURCE = r"""
<style id="zyra-v566-avatar-source-style">
#miniAvatar,#profileAvatar{overflow:hidden!important;padding:0!important}
#miniAvatar img,#profileAvatar img,.own-note .note-avatar img{display:block!important;width:100%!important;height:100%!important;object-fit:cover!important;border-radius:50%!important}
</style>
<script id="zyra-v566-avatar-source-script">
(function(){
 if(window.__zyraV566AvatarSource)return;window.__zyraV566AvatarSource=true;
 const $=id=>document.getElementById(id);
 let authoritative={id:0,name:'',avatar:''},loading=null,observer=null;
 const clean=v=>typeof v==='string'?v.trim():'';
 function initials(){const n=clean(authoritative.name||window.currentUser?.name||window.data?.name);return n?n.slice(0,1).toLocaleUpperCase('pt-PT'):'?';}
 function makeFace(el){
   if(!el)return;
   const src=clean(authoritative.avatar);
   if(src){
     const current=el.querySelector('img');
     if(current&&current.getAttribute('src')===src)return;
     const img=document.createElement('img');img.alt='Fotografia do perfil';img.src=src;img.decoding='async';
     img.onerror=()=>{if(img.parentElement===el)el.textContent=initials()};
     el.replaceChildren(img);
   }else if(el.querySelector('img')||el.textContent!==initials())el.textContent=initials();
 }
 function paint(){
   if(!authoritative.id)return;
   makeFace($('miniAvatar'));makeFace($('profileAvatar'));
   document.querySelectorAll('.own-note .note-avatar').forEach(makeFace);
   // O avatar do compositor e o do perfil devem representar a mesma conta autenticada.
 }
 async function refresh(force=false){
   const id=Number(window.currentUser?.id||window.currentUser?.user_id||0);
   if(!id)return null;
   if(loading&&!force)return loading;
   loading=(async()=>{
     try{
       // Este endpoint exige o parâmetro id e devolve o nome/fotografia do estado do perfil.
       const result=await window.socialRequest('/api/social/profile?id='+encodeURIComponent(id));
       const p=result?.profile;
       if(!p||Number(p.id)!==id)throw new Error('Resposta de perfil inválida.');
       authoritative={id,name:clean(p.name)||clean(window.currentUser?.name),avatar:clean(p.avatar)};
       if(window.currentUser){window.currentUser.name=authoritative.name;window.currentUser.avatar=authoritative.avatar;}
       if(window.data){window.data.name=authoritative.name;window.data.avatar=authoritative.avatar;}
       paint();return p;
     }catch(err){
       // Em falha de rede, não substitui a fotografia confirmada por uma inicial antiga.
       if(!authoritative.id){authoritative={id,name:clean(window.currentUser?.name)||clean(window.data?.name),avatar:clean(window.currentUser?.avatar)||clean(window.data?.avatar)};paint();}
       console.warn('Sincronização do avatar ZYRA:',err.message);return null;
     }finally{loading=null;}
   })();
   return loading;
 }
 function startObserver(){
   if(observer||!document.body)return;
   observer=new MutationObserver(()=>{
     if(!authoritative.id)return;
     const mini=$('miniAvatar'),profile=$('profileAvatar');
     const valid=el=>!el|| (authoritative.avatar?el.querySelector('img')?.getAttribute('src')===authoritative.avatar:el.textContent===initials());
     if(!valid(mini)||!valid(profile))paint();
   });
   observer.observe(document.body,{childList:true,subtree:true});
 }
 const originalRender=window.renderProfile;
 if(typeof originalRender==='function'&&!originalRender.__v566Avatar){
   const wrapped=function(){const result=originalRender.apply(this,arguments);setTimeout(paint,0);setTimeout(()=>refresh(true),80);return result;};
   wrapped.__v566Avatar=true;window.renderProfile=wrapped;
 }
 const originalGo=window.go;
 if(typeof originalGo==='function'&&!originalGo.__v566Avatar){
   const wrapped=function(screen){const result=originalGo.apply(this,arguments);if(screen==='home'||screen==='profile')setTimeout(()=>{paint();refresh(true)},80);return result;};
   wrapped.__v566Avatar=true;window.go=wrapped;
 }
 const originalEnter=window.enterZYRA;
 if(typeof originalEnter==='function'&&!originalEnter.__v566Avatar){
   const wrapped=async function(){const result=await originalEnter.apply(this,arguments);await refresh(true);return result;};
   wrapped.__v566Avatar=true;window.enterZYRA=wrapped;
 }
 window.zyraRefreshProfileAvatar=()=>refresh(true);
 window.addEventListener('zyra:login',()=>setTimeout(()=>refresh(true),80));
 document.addEventListener('DOMContentLoaded',()=>{startObserver();refresh(true)});
 if(document.readyState!=='loading'){startObserver();refresh(true)}
 let attempts=0;const retry=setInterval(()=>{
   const id=Number(window.currentUser?.id||window.currentUser?.user_id||0);
   if(id){refresh(true);if(++attempts>=10)clearInterval(retry);}
   else if(++attempts>=40)clearInterval(retry);
 },500);
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V566_AVATAR_SOURCE + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.66</title>', HTML, count=1)



# ZYRA V5.23.67 — corrige acesso ao estado lexical real da sessão e sincroniza avatar.
_ZYRA_V567_AVATAR_LEXICAL_FIX = r"""
<style id="zyra-v567-avatar-fix-style">
#miniAvatar,#profileAvatar,#menuAvatar{overflow:hidden!important;padding:0!important}
#miniAvatar img,#profileAvatar img,#menuAvatar img{display:block!important;width:100%!important;height:100%!important;object-fit:cover!important;border-radius:50%!important}
</style>
<script id="zyra-v567-avatar-fix-script">
(function(){
 if(window.__zyraV567AvatarFix)return;window.__zyraV567AvatarFix=true;
 const $=id=>document.getElementById(id);
 const clean=v=>typeof v==='string'?v.trim():'';
 // currentUser e data são declarações let globais do código original; não são window.currentUser/window.data.
 function session(){try{return typeof currentUser!=='undefined'?currentUser:null}catch(e){return null}}
 function state(){try{return typeof data!=='undefined'?data:null}catch(e){return null}}
 let confirmed={id:0,name:'',avatar:'',cover:''},pending=null;
 function initial(){const u=session(),d=state();const name=clean(confirmed.name)||clean(d?.name)||clean(u?.name)||'Utilizador';return name.trim().charAt(0).toLocaleUpperCase('pt-PT')||'?'}
 function put(el,src){if(!el)return;const old=el.querySelector('img');if(src){if(old&&old.getAttribute('src')===src)return;const im=document.createElement('img');im.alt='Fotografia do perfil';im.src=src;im.decoding='async';im.onerror=()=>{if(im.parentElement===el)el.textContent=initial()};el.replaceChildren(im)}else{el.textContent=initial()}}
 function paint(){const d=state(),u=session();const src=clean(confirmed.avatar)||clean(d?.avatar)||clean(u?.avatar);put($('miniAvatar'),src);put($('profileAvatar'),src);put($('menuAvatar'),src);document.querySelectorAll('.own-note .note-avatar').forEach(el=>put(el,src));}
 async function reload(){const u=session();const id=Number(u?.id||u?.user_id||0);if(!id||typeof socialRequest!=='function'){paint();return null;}if(pending)return pending;pending=(async()=>{try{const r=await socialRequest('/api/social/profile?id='+encodeURIComponent(id));const p=r?.profile;if(!p||Number(p.id)!==id)throw new Error('A resposta do perfil não corresponde à sessão atual.');confirmed={id,name:clean(p.name)||clean(u.name),avatar:clean(p.avatar),cover:clean(p.cover)};const d=state();if(d){d.name=confirmed.name;d.avatar=confirmed.avatar;d.cover=confirmed.cover;}if(u){u.name=confirmed.name;u.avatar=confirmed.avatar;}paint();return p;}catch(e){console.warn('ZYRA avatar V5.23.67:',e);paint();return null;}finally{pending=null;}})();return pending;}
 // Depois do editor original guardar /api/state, atualiza os avatares com o estado real e confirma no servidor.
 const oldSave=window.saveProfile;
 if(typeof oldSave==='function'&&!oldSave.__zyra567){const wrapped=async function(){const result=await oldSave.apply(this,arguments);const d=state(),u=session();if(d&&u){u.name=d.name;u.avatar=d.avatar||'';confirmed={id:Number(u.id||0),name:clean(d.name),avatar:clean(d.avatar),cover:clean(d.cover)};paint();}await reload();return result;};wrapped.__zyra567=true;window.saveProfile=wrapped;}
 const oldUpdate=window.updateProfile;
 if(typeof oldUpdate==='function'&&!oldUpdate.__zyra567){const wrapped=function(){const result=oldUpdate.apply(this,arguments);paint();return result;};wrapped.__zyra567=true;window.updateProfile=wrapped;}
 const oldRender=window.renderProfile;
 if(typeof oldRender==='function'&&!oldRender.__zyra567){const wrapped=async function(){const result=await oldRender.apply(this,arguments);paint();return result;};wrapped.__zyra567=true;window.renderProfile=wrapped;}
 const oldEnter=window.enterZYRA;
 if(typeof oldEnter==='function'&&!oldEnter.__zyra567){const wrapped=async function(){const result=await oldEnter.apply(this,arguments);await reload();paint();return result;};wrapped.__zyra567=true;window.enterZYRA=wrapped;}
 const oldGo=window.go;
 if(typeof oldGo==='function'&&!oldGo.__zyra567){const wrapped=function(screen){const result=oldGo.apply(this,arguments);if(screen==='home'||screen==='profile')setTimeout(()=>{paint();reload()},0);return result;};wrapped.__zyra567=true;window.go=wrapped;}
 // Captura também alterações do DOM feitas por renderizadores antigos.
 let observer=null;function observe(){if(observer||!document.body||typeof MutationObserver==='undefined')return;observer=new MutationObserver(()=>{const d=state(),u=session();if(!u)return;const src=clean(confirmed.avatar)||clean(d?.avatar)||clean(u?.avatar);for(const id of ['miniAvatar','profileAvatar','menuAvatar']){const el=$(id);if(!el)continue;const im=el.querySelector('img');if(src?(!im||im.getAttribute('src')!==src):!!im)paint();}});observer.observe(document.body,{childList:true,subtree:true});}
 window.zyraRefreshProfileAvatar=reload;
 document.addEventListener('DOMContentLoaded',()=>{observe();reload();paint()});if(document.readyState!=='loading'){observe();reload();paint()}
 window.addEventListener('zyra:login',()=>setTimeout(reload,0));
 let tries=0;const retry=setInterval(()=>{const u=session();if(u?.id){reload();paint();if(++tries>=12)clearInterval(retry)}else if(++tries>=40)clearInterval(retry)},500);
 const badge=$('dbStatus');if(badge)badge.textContent='ZYRA · V5.23.67';document.documentElement.setAttribute('data-zyra-build','5.23.67');
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V567_AVATAR_LEXICAL_FIX + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.67</title>', HTML, count=1)


# ZYRA V5.23.68 — alternância de identidade no cartão de perfil do Menu.
# Inspirado na referência Facebook Lite enviada: botão compacto à direita do cartão.
_ZYRA_V568_MENU_IDENTITY = r"""
<style id="zyra-v568-menu-identity-style">
#menu .zyra-menu-identity-button{width:42px;height:42px;flex:0 0 42px;border:0;border-radius:50%;display:none;align-items:center;justify-content:center;background:#25212d;color:#f7eaff;font-size:22px;font-weight:800;box-shadow:inset 0 0 0 1px #75418c;touch-action:manipulation}
#menu .zyra-menu-identity-button img{width:32px;height:32px;border-radius:50%;object-fit:cover;border:2px solid #c34bff}
.zyra-v568-identity-sheet{position:fixed;z-index:150;left:12px;right:12px;top:calc(env(safe-area-inset-top) + 95px);max-width:540px;margin:auto;padding:15px;border:1px solid #8845aa;border-radius:20px;background:linear-gradient(145deg,#241331,#100a19);box-shadow:0 18px 55px #000c;color:#fff;display:none;max-height:70vh;overflow:auto}
.zyra-v568-identity-sheet.open{display:block}.zyra-v568-identity-sheet h3{margin:0 0 5px;font-size:17px}.zyra-v568-identity-sheet p{margin:0 0 12px;color:#c9b6d7;font-size:12px;line-height:1.45}
.zyra-v568-identity-option{width:100%;display:flex;align-items:center;gap:11px;text-align:left;padding:10px;margin:7px 0;border:1px solid #4b315c;border-radius:14px;background:#21152d;color:#fff}
.zyra-v568-identity-option.active{border-color:#d45bff;background:linear-gradient(100deg,#40175c,#281632)}
.zyra-v568-identity-option .face{width:42px;height:42px;flex:0 0 42px;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:linear-gradient(135deg,#8121ff,#e52bc5);font-weight:850}
.zyra-v568-identity-option .face img{width:100%;height:100%;object-fit:cover}.zyra-v568-identity-option .copy{min-width:0;flex:1}.zyra-v568-identity-option b{display:block;font-size:14px}.zyra-v568-identity-option small{display:block;color:#c7b4d3;font-size:11px;margin-top:2px}.zyra-v568-identity-option .tick{color:#e45cff;font-size:18px}
body.zyra-light .zyra-v568-identity-sheet{background:#fff;color:#241331;border-color:#ddc2ea}body.zyra-light .zyra-v568-identity-sheet p,body.zyra-light .zyra-v568-identity-option small{color:#705c7b}body.zyra-light .zyra-v568-identity-option{background:#f7f0fa;color:#241331;border-color:#e3d2eb}body.zyra-light .zyra-v568-identity-option.active{background:#f0ddfa;border-color:#a54bc8}
</style>
<script id="zyra-v568-menu-identity-script">
(function(){
 if(window.__zyraV568MenuIdentity)return;window.__zyraV568MenuIdentity=true;
 const $=id=>document.getElementById(id),safe=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function user(){try{return typeof currentUser!=='undefined'?currentUser:(window.currentUser||null)}catch(e){return window.currentUser||null}}
 function avatarOf(u){return String(u?.avatar||'').trim()}
 let pages=[],active=Number(localStorage.getItem('zyra_active_page_id')||0)||0,button=null,sheet=null;
 function profileCard(){return document.querySelector('#menu > .card[onclick*="profile"]')}
 function close(){sheet?.classList.remove('open')}
 function option(id,name,avatar,sub,isActive){return '<button type="button" class="zyra-v568-identity-option '+(isActive?'active':'')+'" data-identity-id="'+id+'"><span class="face">'+(avatar?'<img src="'+safe(avatar)+'" alt="">':safe((name||'U').trim().charAt(0).toLocaleUpperCase('pt-PT')||'U'))+'</span><span class="copy"><b>'+safe(name)+'</b><small>'+safe(sub)+'</small></span><span class="tick">'+(isActive?'✓':'')+'</span></button>'}
 function renderSheet(){if(!sheet)return;const u=user()||{},selected=pages.find(p=>Number(p.id)===active);sheet.innerHTML='<h3>Trocar de conta</h3><p>Escolhe se queres utilizar a ZYRA como perfil pessoal ou como uma das tuas Páginas. A tua escolha também define com que identidade vais publicar e interagir no Feed.</p>'+option(0,u.name||'Perfil pessoal',avatarOf(u),'Conta pessoal',!active)+pages.map(p=>option(Number(p.id),p.name,p.avatar||'',p.role==='admin'?'Administras esta Página':'Tens acesso a esta Página',Number(p.id)===active)).join('');sheet.querySelectorAll('[data-identity-id]').forEach(el=>el.addEventListener('click',async()=>{const id=Number(el.dataset.identityId)||0;try{if(typeof window.zyraSetPageIdentity==='function'){const ok=await window.zyraSetPageIdentity(id);if(ok===false)return;}else{throw new Error('A alternância de identidade não está disponível nesta sessão.')}}catch(e){window.toast?.(e.message||'Não foi possível trocar de identidade.');return}active=id;if(id)localStorage.setItem('zyra_active_page_id',String(id));else localStorage.removeItem('zyra_active_page_id');close();if(id){const pg=pages.find(x=>Number(x.id)===id);if(pg&&typeof window.openZYRAPageAdvanced52352==='function')await window.openZYRAPageAdvanced52352(id);else if(typeof window.go==='function')window.go('home')}else{document.body.classList.remove('zyra-page-open');const detail=$('zyraPageDetail530'),directory=$('zyraPagesDirectory530');if(detail)detail.hidden=true;if(directory)directory.hidden=false;if(typeof window.go==='function')window.go('profile')}paintButton();}));}
 function ensureSheet(){if(sheet)return;sheet=document.createElement('div');sheet.className='zyra-v568-identity-sheet';sheet.id='zyraV568IdentitySheet';document.body.appendChild(sheet);document.addEventListener('click',e=>{if(sheet?.classList.contains('open')&&!sheet.contains(e.target)&&!button?.contains(e.target))close()});}
 function paintButton(){document.querySelectorAll('.topactions .zyraIdentityTab').forEach(x=>x.remove());const card=profileCard();if(!card)return;const line=card.firstElementChild;if(!line)return;let right=line.querySelector('.zyra-menu-identity-button');if(!right){right=document.createElement('button');right.type='button';right.className='zyra-menu-identity-button';right.setAttribute('aria-label','Trocar entre perfil e Página');right.title='Trocar de conta';right.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();ensureSheet();renderSheet();sheet.classList.toggle('open')});const chevron=line.lastElementChild;if(chevron)line.insertBefore(right,chevron);else line.appendChild(right)}button=right;right.style.display=pages.length?'inline-flex':'none';const pg=pages.find(x=>Number(x.id)===active),u=user()||{},src=pg?.avatar||(pg?'':avatarOf(u)),name=pg?.name||u.name||'Perfil pessoal';right.innerHTML=src?'<img src="'+safe(src)+'" alt="">':'⌄';right.title='A utilizar '+name+' · Tocar para trocar';}
 async function load(){const u=user(),id=Number(u?.id||u?.user_id||0);if(!id){pages=[];paintButton();return}try{if(typeof socialRequest!=='function')throw new Error('Sessão ainda não pronta');const r=await socialRequest('/api/social/pages/mine');pages=Array.isArray(r?.pages)?r.pages:[]}catch(e){pages=[]}if(active&&!pages.some(p=>Number(p.id)===active)){active=0;localStorage.removeItem('zyra_active_page_id');try{await window.zyraSetPageIdentity?.(0)}catch(e){}}paintButton();}
 const oldGo=window.go;if(typeof oldGo==='function'&&!oldGo.__v568){const wrapped=function(id){const r=oldGo.apply(this,arguments);if(id==='menu')setTimeout(()=>{load();paintButton()},0);return r};wrapped.__v568=true;window.go=wrapped}
 const oldEnter=window.enterZYRA;if(typeof oldEnter==='function'&&!oldEnter.__v568){const wrapped=async function(){const r=await oldEnter.apply(this,arguments);await load();return r};wrapped.__v568=true;window.enterZYRA=wrapped}
 window.addEventListener('zyra:login',()=>setTimeout(load,0));document.addEventListener('DOMContentLoaded',()=>{load();paintButton()});if(document.readyState!=='loading'){load();paintButton()}
 let tries=0;const timer=setInterval(()=>{if(user()?.id){load();if(++tries>=20)clearInterval(timer)}else if(++tries>=50)clearInterval(timer)},500);
 window.zyraRefreshMenuIdentity=load;
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V568_MENU_IDENTITY + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.68</title>', HTML, count=1)



# ZYRA V5.23.69 — propriedade segura das Páginas, convites de gestores e seletor corrigido.
# O proprietário é sempre a autoridade máxima, independentemente de registos antigos em zyra_page_members.
_ZYRA_V569_SCHEMA_PREVIOUS = init_db
def _zyra_v569_init_db():
    _ZYRA_V569_SCHEMA_PREVIOUS()
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS zyra_page_manager_invites(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          page_id INTEGER NOT NULL,
          invited_user_id INTEGER NOT NULL,
          invited_by_user_id INTEGER NOT NULL,
          status TEXT NOT NULL DEFAULT 'pending',
          created_at REAL NOT NULL,
          responded_at REAL,
          UNIQUE(page_id,invited_user_id),
          FOREIGN KEY(page_id) REFERENCES zyra_pages(id) ON DELETE CASCADE,
          FOREIGN KEY(invited_user_id) REFERENCES auth_users(id) ON DELETE CASCADE,
          FOREIGN KEY(invited_by_user_id) REFERENCES auth_users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_zyra_page_invites_user_status
          ON zyra_page_manager_invites(invited_user_id,status,created_at);
        """)
        # Reparação idempotente: o owner recebe sempre a associação admin, sem alterar o owner_id.
        db.execute("""INSERT OR IGNORE INTO zyra_page_members(page_id,user_id,role,joined_at)
                      SELECT id,owner_id,'admin',COALESCE(created_at,?) FROM zyra_pages
                      WHERE owner_id IS NOT NULL""", (time.time(),))
        db.execute("""UPDATE zyra_page_members SET role='admin'
                      WHERE EXISTS(SELECT 1 FROM zyra_pages p
                                   WHERE p.id=zyra_page_members.page_id
                                     AND p.owner_id=zyra_page_members.user_id)""")
init_db = _zyra_v569_init_db

# Autoridade canónica: owner_id ou membro editor. O dono nunca perde os privilégios.
def _zyra_v569_page_access(db, page_id, user_id):
    return db.execute("""SELECT p.id,p.name,p.avatar,p.cover,p.owner_id,
        CASE WHEN p.owner_id=? THEN 'owner' ELSE COALESCE(m.role,'editor') END AS role
        FROM zyra_pages p LEFT JOIN zyra_page_members m
          ON m.page_id=p.id AND m.user_id=?
        WHERE p.id=? AND (p.owner_id=? OR m.role IN ('admin','editor'))""",
        (int(user_id),int(user_id),int(page_id),int(user_id))).fetchone()

_ZYRA_V569_GET_PREVIOUS = ZYRAHandler.do_GET
def _zyra_v569_get(self):
    from urllib.parse import urlparse,parse_qs
    parsed=urlparse(self.path); route=parsed.path; qs=parse_qs(parsed.query)
    if route in ('/api/social/pages/team','/api/social/pages/invitations'):
        user=self.current_user()
        if not user:
            self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        with connect_db() as db:
            if route.endswith('/invitations'):
                rows=db.execute("""SELECT i.id,i.page_id,i.created_at,p.name AS page_name,p.avatar AS page_avatar,
                                  u.name AS invited_by_name
                                  FROM zyra_page_manager_invites i
                                  JOIN zyra_pages p ON p.id=i.page_id
                                  JOIN auth_users u ON u.id=i.invited_by_user_id
                                  WHERE i.invited_user_id=? AND i.status='pending'
                                  ORDER BY i.created_at DESC""",(user['id'],)).fetchall()
                self.send_json(200,{'invitations':[dict(x) for x in rows]}); return
            page_id=int((qs.get('page_id') or ['0'])[0] or 0)
            page=db.execute('SELECT id,name,owner_id FROM zyra_pages WHERE id=?',(page_id,)).fetchone()
            if not page:
                self.send_json(404,{'error':'Página não encontrada.'}); return
            if int(page['owner_id']) != int(user['id']):
                self.send_json(403,{'error':'Só o proprietário pode gerir a equipa desta Página.'}); return
            members=db.execute("""SELECT m.user_id,m.role,m.joined_at,u.name,u.email,
                                 CASE WHEN p.owner_id=m.user_id THEN 1 ELSE 0 END AS is_owner
                                 FROM zyra_page_members m JOIN auth_users u ON u.id=m.user_id
                                 JOIN zyra_pages p ON p.id=m.page_id
                                 WHERE m.page_id=? ORDER BY is_owner DESC,m.joined_at ASC""",(page_id,)).fetchall()
            invites=db.execute("""SELECT i.id,i.invited_user_id,u.name,u.email,i.created_at
                                 FROM zyra_page_manager_invites i JOIN auth_users u ON u.id=i.invited_user_id
                                 WHERE i.page_id=? AND i.status='pending' ORDER BY i.created_at DESC""",(page_id,)).fetchall()
        self.send_json(200,{'page':dict(page),'members':[dict(x) for x in members],'invites':[dict(x) for x in invites]}); return
    return _ZYRA_V569_GET_PREVIOUS(self)
ZYRAHandler.do_GET=_zyra_v569_get

_ZYRA_V569_POST_PREVIOUS = ZYRAHandler.do_POST
def _zyra_v569_post(self):
    route=self.path.split('?',1)[0]
    if route in ('/api/social/pages/team/invite','/api/social/pages/team/remove','/api/social/pages/team/leave','/api/social/pages/invitations/respond'):
        user=self.current_user()
        if not user:
            self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        try: payload=self.read_json()
        except Exception as e:
            self.send_json(400,{'error':str(e)}); return
        with connect_db() as db:
            if route.endswith('/invitations/respond'):
                invite_id=int(payload.get('invite_id',0)); decision=str(payload.get('decision','')).lower()
                invite=db.execute("SELECT * FROM zyra_page_manager_invites WHERE id=? AND invited_user_id=? AND status='pending'",(invite_id,user['id'])).fetchone()
                if not invite:
                    self.send_json(404,{'error':'Este convite já não está disponível.'}); return
                if decision=='accept':
                    page=db.execute('SELECT owner_id FROM zyra_pages WHERE id=?',(invite['page_id'],)).fetchone()
                    if not page:
                        db.execute("UPDATE zyra_page_manager_invites SET status='cancelled',responded_at=? WHERE id=?",(time.time(),invite_id))
                        self.send_json(404,{'error':'A Página já não existe.'}); return
                    if int(page['owner_id'])==int(user['id']):
                        db.execute("UPDATE zyra_page_manager_invites SET status='accepted',responded_at=? WHERE id=?",(time.time(),invite_id))
                    else:
                        db.execute("INSERT INTO zyra_page_members(page_id,user_id,role,joined_at) VALUES(?,?, 'editor',?) ON CONFLICT(page_id,user_id) DO UPDATE SET role=CASE WHEN zyra_page_members.role='admin' THEN 'admin' ELSE 'editor' END",(invite['page_id'],user['id'],time.time()))
                        db.execute("UPDATE zyra_page_manager_invites SET status='accepted',responded_at=? WHERE id=?",(time.time(),invite_id))
                    self.send_json(200,{'ok':True,'accepted':True,'page_id':int(invite['page_id'])}); return
                if decision=='decline':
                    db.execute("UPDATE zyra_page_manager_invites SET status='declined',responded_at=? WHERE id=?",(time.time(),invite_id))
                    self.send_json(200,{'ok':True,'accepted':False}); return
                self.send_json(400,{'error':'Escolha aceitar ou recusar o convite.'}); return

            page_id=int(payload.get('page_id',0)); page=db.execute('SELECT id,owner_id,name FROM zyra_pages WHERE id=?',(page_id,)).fetchone()
            if not page:
                self.send_json(404,{'error':'Página não encontrada.'}); return
            # Convites e remoções são exclusivos do proprietário, nunca de editores.
            if int(page['owner_id']) != int(user['id']):
                self.send_json(403,{'error':'Só o proprietário pode convidar ou remover gestores.'}); return
            if route.endswith('/invite'):
                email=str(payload.get('email','')).strip().lower()
                if not email or len(email)>254 or '@' not in email:
                    self.send_json(400,{'error':'Indica o e-mail da conta que queres convidar.'}); return
                target=db.execute('SELECT id,name,email FROM auth_users WHERE email=? COLLATE NOCASE',(email,)).fetchone()
                if not target:
                    self.send_json(404,{'error':'Não existe uma conta ZYRA com esse e-mail.'}); return
                if int(target['id'])==int(user['id']):
                    self.send_json(400,{'error':'Já és o proprietário desta Página.'}); return
                existing=db.execute('SELECT role FROM zyra_page_members WHERE page_id=? AND user_id=?',(page_id,target['id'])).fetchone()
                if existing:
                    self.send_json(409,{'error':'Esta pessoa já faz parte da equipa da Página.'}); return
                old=db.execute("SELECT id,status FROM zyra_page_manager_invites WHERE page_id=? AND invited_user_id=?",(page_id,target['id'])).fetchone()
                if old and old['status']=='pending':
                    self.send_json(409,{'error':'Já existe um convite pendente para esta pessoa.'}); return
                if old:
                    db.execute("UPDATE zyra_page_manager_invites SET invited_by_user_id=?,status='pending',created_at=?,responded_at=NULL WHERE id=?",(user['id'],time.time(),old['id']))
                    invite_id=int(old['id'])
                else:
                    cur=db.execute("INSERT INTO zyra_page_manager_invites(page_id,invited_user_id,invited_by_user_id,status,created_at) VALUES(?,?,?,'pending',?)",(page_id,target['id'],user['id'],time.time()))
                    invite_id=int(cur.lastrowid)
                self.send_json(201,{'ok':True,'invite_id':invite_id,'user_name':target['name'],'page_name':page['name']}); return
            if route.endswith('/remove'):
                target_id=int(payload.get('user_id',0))
                if target_id==int(page['owner_id']):
                    self.send_json(403,{'error':'O proprietário não pode ser removido da própria Página.'}); return
                member=db.execute('SELECT role FROM zyra_page_members WHERE page_id=? AND user_id=?',(page_id,target_id)).fetchone()
                if not member:
                    self.send_json(404,{'error':'Este gestor já não pertence à equipa.'}); return
                db.execute('DELETE FROM zyra_page_members WHERE page_id=? AND user_id=?',(page_id,target_id))
                db.execute("UPDATE zyra_page_manager_invites SET status='revoked',responded_at=? WHERE page_id=? AND invited_user_id=? AND status IN ('pending','accepted')",(time.time(),page_id,target_id))
                self.send_json(200,{'ok':True,'removed_user_id':target_id}); return
            if route.endswith('/leave'):
                successor_id=int(payload.get('successor_user_id',0))
                successor=db.execute('SELECT role FROM zyra_page_members WHERE page_id=? AND user_id=?',(page_id,successor_id)).fetchone()
                if not successor or successor_id==int(page['owner_id']):
                    self.send_json(400,{'error':'Escolhe um gestor atual para receber a propriedade antes de saíres.'}); return
                # Transferência atómica: a Página nunca fica sem proprietário.
                db.execute('UPDATE zyra_pages SET owner_id=? WHERE id=?',(successor_id,page_id))
                db.execute("UPDATE zyra_page_members SET role='admin' WHERE page_id=? AND user_id=?",(page_id,successor_id))
                db.execute('DELETE FROM zyra_page_members WHERE page_id=? AND user_id=?',(page_id,user['id']))
                self.send_json(200,{'ok':True,'new_owner_id':successor_id,'left_page':True}); return
    return _ZYRA_V569_POST_PREVIOUS(self)
ZYRAHandler.do_POST=_zyra_v569_post

_ZYRA_V569_UI = r"""
<style id="zyra-v569-team-style">
.zyra-team-panel{margin:12px 0;padding:14px;border:1px solid #67407b;border-radius:17px;background:linear-gradient(145deg,#21132e,#150d1e)}
.zyra-team-panel h3{margin:0 0 8px}.zyra-team-row{display:flex;align-items:center;gap:10px;padding:10px 0;border-bottom:1px solid #493052}.zyra-team-row:last-child{border-bottom:0}.zyra-team-row .info{flex:1;min-width:0}.zyra-team-row small{display:block;color:#c6b1d4}.zyra-team-row button{border:1px solid #78458f;background:#321b42;border-radius:10px;padding:8px 10px}.zyra-team-invite{display:flex;gap:7px;margin:10px 0}.zyra-team-invite input{flex:1;min-width:0;background:#100a18;color:white;border:1px solid #624071;border-radius:11px;padding:10px}.zyra-team-invite button,.zyra-invite-action{background:linear-gradient(100deg,#801bff,#e52ac5)!important;color:#fff;border:0!important;border-radius:11px;padding:10px 12px}.zyra-invite-card{padding:11px;border:1px solid #644079;border-radius:13px;margin:8px 0;background:#21142d}.zyra-invite-card .actions{margin-top:8px}
</style>
<script id="zyra-v569-team-script">
(function(){
 if(window.__zyraV569Team)return;window.__zyraV569Team=true;
 const $=id=>document.getElementById(id),esc=s=>String(s??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
 function toast(s){if(typeof window.toast==='function')window.toast(s);else alert(s)}
 async function req(path,method='GET',data){return await window.socialRequest(path,method,data)}
 function user(){try{return typeof currentUser!=='undefined'?currentUser:(window.currentUser||null)}catch(e){return window.currentUser||null}}
 let managedPages=[],active=Number(localStorage.getItem('zyra_active_page_id')||0)||0;
 async function fetchManaged(){try{const r=await req('/api/social/pages/mine');managedPages=Array.isArray(r.pages)?r.pages:[]}catch(e){managedPages=[]}return managedPages}
 // Substitui todos os setters antigos que consultavam variáveis privadas diferentes entre scripts.
 window.zyraSetPageIdentity=async function(id){id=Number(id)||0;await fetchManaged();if(id&&!managedPages.some(p=>Number(p.id)===id)){toast('Esta conta não é proprietária nem gestora desta Página.');return false}
   active=id;if(id)localStorage.setItem('zyra_active_page_id',String(id));else localStorage.removeItem('zyra_active_page_id');
   if(typeof window.loadSocialFeed==='function')await window.loadSocialFeed(true);
   document.dispatchEvent(new CustomEvent('zyra:identity-changed',{detail:{page_id:id}}));return true;};
 window.zyraActivePageIdentity=()=>managedPages.find(p=>Number(p.id)===active)||null;
 // A associação do proprietário é reparada pelo servidor e a lista de /mine inclui owner_id.
 async function teamPanel(pageId){const detail=$('zyraPageDetail530');if(!detail)return;let panel=$('zyraV569TeamPanel');if(!panel){panel=document.createElement('section');panel.id='zyraV569TeamPanel';panel.className='zyra-team-panel';detail.appendChild(panel)}panel.innerHTML='<h3>Equipa da Página</h3><p class="small">Apenas o proprietário pode convidar ou remover gestores. Os gestores não podem remover o proprietário nem alterar a propriedade da Página.</p><div class="zyra-team-invite"><input id="zyraV569InviteEmail" type="email" placeholder="E-mail da conta ZYRA"><button id="zyraV569SendInvite">Convidar</button></div><div id="zyraV569TeamRows" class="small">A carregar equipa…</div>';
   const input=$('zyraV569InviteEmail'),send=$('zyraV569SendInvite'),rows=$('zyraV569TeamRows');
   async function refresh(){try{const r=await req('/api/social/pages/team?page_id='+encodeURIComponent(pageId));let html=(r.members||[]).map(m=>'<div class="zyra-team-row"><div class="info"><b>'+esc(m.name)+'</b><small>'+esc(m.email)+' · '+(m.is_owner?'Proprietário':'Gestor')+'</small></div>'+(m.is_owner?'<b>👑 Dono</b>':'<button data-remove-manager="'+Number(m.user_id)+'">Remover</button>')+'</div>').join('');html+=(r.invites||[]).map(i=>'<div class="zyra-team-row"><div class="info"><b>'+esc(i.name)+'</b><small>'+esc(i.email)+' · Convite pendente</small></div><small>Pendente</small></div>').join('');const managers=(r.members||[]).filter(m=>!m.is_owner);if(managers.length)html+='<div class="zyra-team-invite\><select id="zyraV569Successor" style="flex:1;min-width:0;background:#100a18;color:white;border:1px solid #624071;border-radius:11px;padding:10px">'+managers.map(m=>'<option value="'+Number(m.user_id)+'">'+esc(m.name)+' — novo proprietário</option>').join('')+'</select><button id="zyraV569Transfer">Transferir e sair</button></div>';rows.innerHTML=(html||'Ainda não existem outros gestores.')+(managers.length?'':'<p class="small">Para saíres da Página, primeiro convida um gestor e transfere-lhe a propriedade.</p>');rows.querySelectorAll('[data-remove-manager]').forEach(b=>b.onclick=async()=>{if(!confirm('Remover esta pessoa da equipa da Página?'))return;try{await req('/api/social/pages/team/remove','POST',{page_id:pageId,user_id:Number(b.dataset.removeManager)});toast('Gestor removido.');refresh()}catch(e){toast(e.message||'Não foi possível remover.')}});const transfer=$('zyraV569Transfer');if(transfer)transfer.onclick=async()=>{const successor=Number($('zyraV569Successor')?.value||0);if(!successor||!confirm('Transferir a propriedade desta Página e sair da equipa? Esta ação não pode ser desfeita.'))return;try{await req('/api/social/pages/team/leave','POST',{page_id:pageId,successor_user_id:successor});localStorage.removeItem('zyra_active_page_id');toast('Propriedade transferida. Já não és gestor desta Página.');await fetchManaged();if(typeof window.go==='function')window.go('home')}catch(e){toast(e.message||'Não foi possível transferir a propriedade.')}}}catch(e){rows.textContent=e.message||'Não foi possível carregar a equipa.'}}
   send.onclick=async()=>{const email=(input.value||'').trim();if(!email){toast('Escreve o e-mail da pessoa que queres convidar.');return}send.disabled=true;try{const r=await req('/api/social/pages/team/invite','POST',{page_id:pageId,email});input.value='';toast('Convite enviado para '+(r.user_name||email)+'.');await refresh()}catch(e){toast(e.message||'Não foi possível enviar o convite.')}finally{send.disabled=false}};
   await refresh();}
 window.zyraOpenPageTeam=teamPanel;
 // Acrescenta gestão da equipa apenas quando o utilizador é o proprietário.
 const oldOpen=window.openZYRAPageAdvanced52352;
 if(typeof oldOpen==='function'&&!oldOpen.__v569){const wrapped=async function(id){const r=await oldOpen.apply(this,arguments);try{const pages=await fetchManaged(),p=pages.find(x=>Number(x.id)===Number(id));if(p&&p.role==='admin'){const actions=$('zyraPageDetail530')?.querySelector('.zyra-page-actions');if(actions&&!$('zyraV569TeamButton')){const b=document.createElement('button');b.id='zyraV569TeamButton';b.type='button';b.textContent='♙ Gerir equipa';b.onclick=()=>teamPanel(Number(id));actions.appendChild(b)}}}catch(e){}return r};wrapped.__v569=true;window.openZYRAPageAdvanced52352=wrapped}
 // Convites recebidos: painel aparece na área Páginas, com aceitar/recusar.
 async function loadInvites(){const host=$('zyraPagesDirectory530');if(!host)return;let box=$('zyraV569ReceivedInvites');if(!box){box=document.createElement('div');box.id='zyraV569ReceivedInvites';box.className='card';host.insertBefore(box,host.firstChild)}try{const r=await req('/api/social/pages/invitations');const list=r.invitations||[];box.innerHTML='<h3>Convites para gerir Páginas</h3>'+(list.length?list.map(i=>'<div class="zyra-invite-card"><b>'+esc(i.page_name)+'</b><p class="small">Foste convidado por '+esc(i.invited_by_name)+' para gerir esta Página.</p><div class="actions"><button class="zyra-invite-action" data-invite-accept="'+Number(i.id)+'">Aceitar</button><button data-invite-decline="'+Number(i.id)+'">Recusar</button></div></div>').join(''):'<p class="small">Não tens convites pendentes.</p>');box.querySelectorAll('[data-invite-accept],[data-invite-decline]').forEach(b=>b.onclick=async()=>{const accept=b.hasAttribute('data-invite-accept'),id=Number(b.dataset.inviteAccept||b.dataset.inviteDecline);try{const out=await req('/api/social/pages/invitations/respond','POST',{invite_id:id,decision:accept?'accept':'decline'});toast(accept?'Convite aceite. Já podes utilizar esta Página.':'Convite recusado.');await loadInvites();await fetchManaged()}catch(e){toast(e.message||'Não foi possível responder ao convite.')}})}catch(e){box.innerHTML='<h3>Convites para gerir Páginas</h3><p class="small">Não foi possível carregar os convites.</p>'}}
 const oldLoad=window.loadZYRAPages530;if(typeof oldLoad==='function'&&!oldLoad.__v569){const wrapped=async function(){const r=await oldLoad.apply(this,arguments);await loadInvites();return r};wrapped.__v569=true;window.loadZYRAPages530=wrapped}
 // Atualiza o contexto de identidade no feed sem depender das variáveis lexicais antigas.
 const oldRequest=window.socialRequest;if(typeof oldRequest==='function'&&!oldRequest.__v569){const wrapped=function(path,method='GET',data){const clean=String(path||'').split('?')[0],m=String(method||'GET').toUpperCase();if((Number(localStorage.getItem('zyra_active_page_id')||0)||0)&&m==='GET'&&clean==='/api/social/feed'){const parts=String(path).split('?');const params=new URLSearchParams(parts.slice(1).join('?'));params.set('acting_page_id',String(active));path=parts[0]+'?'+params.toString()}if((Number(localStorage.getItem('zyra_active_page_id')||0)||0)&&m!=='GET'&&['/api/social/posts','/api/social/loops','/api/social/reaction','/api/social/like','/api/social/comment','/api/social/reply','/api/social/posts/share','/api/social/stories/create'].includes(clean)){data={...(data||{}),page_id:(Number(localStorage.getItem('zyra_active_page_id')||0)||0)}}return oldRequest.call(this,path,method,data)};wrapped.__v569=true;window.socialRequest=wrapped}
 async function boot(){await fetchManaged();active=Number(localStorage.getItem('zyra_active_page_id')||0)||0;if(active&&!managedPages.some(p=>Number(p.id)===active)){active=0;localStorage.removeItem('zyra_active_page_id')} }
 document.addEventListener('DOMContentLoaded',boot);if(document.readyState!=='loading')boot();window.addEventListener('zyra:login',()=>setTimeout(boot,80));window.zyraRefreshPageTeam=fetchManaged;
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V569_UI + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.69</title>', HTML, count=1)




# ZYRA V5.23.71 — troca de identidade integrada ao Feed e correção de paginação.
_ZYRA_V570_IDENTITY_FLOW = r"""
<style id="zyra-v570-identity-flow-style">
/* O seletor fica no menu/barra de navegação, não ocupa espaço no Feed. */
#home #zyraIdentityMount,#home>.zyraIdentityNavigationMount{display:none!important}
.zyra-page-profile-actions .zyra-page-follow.zyra-v570-pro-panel{min-width:0;padding:13px 18px;font-weight:800;background:linear-gradient(105deg,#801bff,#df25c8);border:0;color:#fff;box-shadow:0 5px 18px #a020ff35}
</style>
<script id="zyra-v570-identity-flow-script">
(function(){
 if(window.__zyraV570IdentityFlow)return;window.__zyraV570IdentityFlow=true;
 const $=id=>document.getElementById(id);
 const activeId=()=>Number(localStorage.getItem('zyra_active_page_id')||0)||0;
 const esc=s=>String(s??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
 let managed=[];
 async function refreshPages(){try{const r=await window.socialRequest('/api/social/pages/mine');managed=Array.isArray(r.pages)?r.pages:[]}catch(e){managed=[]}return managed}
 function user(){try{return window.currentUser||(typeof currentUser!=='undefined'?currentUser:null)||{}}catch(e){return window.currentUser||{}}}
 function paintIdentity(){
   const id=activeId(),page=managed.find(p=>Number(p.id)===id),u=user();
   const avatar=page?.avatar||u.avatar||'';
   const face=avatar?'<img src="'+esc(avatar)+'" alt="">':esc((page?.name||u.name||'Z').trim().charAt(0).toUpperCase());
   const mini=$('miniAvatar');if(mini)mini.innerHTML=face;
   const composer=document.querySelector('#home .composer');
   if(composer){const av=composer.querySelector('#miniAvatar,.avatar,.composer-avatar,[data-role="composer-avatar"]');if(av)av.innerHTML=face;}
   const quick=$('quickPostText');if(quick)quick.placeholder=page?'Publicar como '+page.name+'...':'O que queres partilhar hoje?';
   document.body.classList.toggle('zyra-acting-as-page',!!page);
   document.body.dataset.zyraActivePage=page?String(page.id):'';
 }
 async function goHome(){
   document.body.classList.remove('zyra-page-open');
   const d=$('zyraPageDetail530'),dir=$('zyraPagesDirectory530');if(d)d.hidden=true;if(dir)dir.hidden=false;
   if(typeof window.go==='function')window.go('home');
   else document.querySelectorAll('.screen').forEach(x=>x.classList.toggle('active',x.id==='home'));
   await new Promise(resolve=>setTimeout(resolve,40));
   if(typeof window.loadSocialFeed==='function')await window.loadSocialFeed(true);
   paintIdentity();window.scrollTo({top:0,behavior:'smooth'});
 }
 // Corrige o erro "Paginação inválida": preserva limit/offset e substitui apenas acting_page_id.
 const oldRequest=window.socialRequest;
 if(typeof oldRequest==='function'&&!oldRequest.__zyraV570QueryFix){
   const wrapped=function(path,method='GET',data){
     const raw=String(path||''),parts=raw.split('?'),base=parts.shift(),query=parts.join('?');
     const m=String(method||'GET').toUpperCase();
     if(m==='GET'&&base==='/api/social/feed'){
       const params=new URLSearchParams(query);
       params.delete('acting_page_id');
       if(activeId())params.set('acting_page_id',String(activeId()));
       path=base+(params.toString()?'?'+params.toString():'');
     }
     if(m!=='GET'&&activeId()&&['/api/social/posts','/api/social/loops','/api/social/reaction','/api/social/like','/api/social/comment','/api/social/reply','/api/social/posts/share'].includes(base))data={...(data||{}),page_id:activeId()};
     return oldRequest.call(this,path,method,data);
   };
   wrapped.__zyraV570QueryFix=true;window.socialRequest=wrapped;
 }
 // A escolha no seletor abre o Feed principal com a identidade escolhida, não o diretório/perfil público da Página.
 document.addEventListener('click',async function(ev){
   const choice=ev.target.closest('.zyra-v568-identity-option[data-identity-id]');
   if(!choice)return;
   ev.preventDefault();ev.stopPropagation();ev.stopImmediatePropagation();
   const id=Number(choice.dataset.identityId)||0;
   await refreshPages();
   if(id&&!managed.some(p=>Number(p.id)===id)){window.toast?.('Não tens permissão para gerir esta Página.');return;}
   const setter=window.zyraSetPageIdentity;
   if(typeof setter==='function'){const ok=await setter(id);if(ok===false)return;}
   else{if(id)localStorage.setItem('zyra_active_page_id',String(id));else localStorage.removeItem('zyra_active_page_id');}
   await refreshPages();paintIdentity();
   const sheet=$('zyraV568IdentitySheet');sheet?.classList.remove('open');
   await goHome();
   window.toast?.(id?'Feed aberto como Página.':'Voltaste ao Feed do teu perfil.');
 },true);
 // Os botões de navegação para o perfil abrem o perfil da Página quando essa identidade está ativa.
 const oldGo=window.go;
 if(typeof oldGo==='function'&&!oldGo.__zyraV570ProfileRoute){
   const wrapped=function(id){
     if(id==='profile'&&activeId()){
       const page=managed.find(p=>Number(p.id)===activeId());
       if(page&&typeof window.openZYRAPageAdvanced52352==='function'){window.openZYRAPageAdvanced52352(page.id);return;}
     }
     return oldGo.apply(this,arguments);
   };
   wrapped.__zyraV570ProfileRoute=true;window.go=wrapped;
 }
 // Na vista pública da Página, o botão principal passa a ser Painel profissional, como no perfil pessoal.
 const oldOpen=window.openZYRAPageAdvanced52352;
 if(typeof oldOpen==='function'&&!oldOpen.__zyraV570PanelButton){
   const wrapped=async function(id){
     const result=await oldOpen.apply(this,arguments);
     const detail=$('zyraPageDetail530'),btn=detail?.querySelector('.zyra-page-profile-actions .zyra-page-follow');
     if(btn&&btn.textContent.includes('Gerir Página')){
       btn.textContent='Painel profissional';btn.classList.add('zyra-v570-pro-panel');
       btn.onclick=function(){if(typeof window.openZYRAPageStudio52352==='function')window.openZYRAPageStudio52352();else window.toast?.('Painel profissional da Página indisponível.');};
     }
     return result;
   };
   wrapped.__zyraV570PanelButton=true;window.openZYRAPageAdvanced52352=wrapped;
 }
 document.addEventListener('zyra:identity-changed',async()=>{await refreshPages();paintIdentity()});
 document.addEventListener('DOMContentLoaded',async()=>{await refreshPages();paintIdentity()});
 window.addEventListener('zyra:login',async()=>{await refreshPages();paintIdentity()});
 if(document.readyState!=='loading'){refreshPages().then(paintIdentity)}
 window.zyraRefreshIdentityV570=async()=>{await refreshPages();paintIdentity()};
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V570_IDENTITY_FLOW + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.70</title>', HTML, count=1)



if __name__ == "__main__":
    init_db()
    print("\nZYRA V5.23.70 iniciada!")
    print("Base de dados:", DB_PATH)
    print(f"Servidor pronto em {HOST}:{PORT}")
    print("Recuperação de palavra-passe: configura SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM e ZYRA_PUBLIC_URL no Railway.")
    print("NOTA: configura HTTPS e um Volume persistente no Railway antes de abrir ao público.")
    try:
        ThreadingHTTPServer((HOST, PORT), ZYRAHandler).serve_forever()
    except KeyboardInterrupt:
        print("\nServidor ZYRA encerrado.")


# ============================================================
# ZYRA V5.23.71 — identidade ativa consistente (Feed, reações e Stories)
# Migração aditiva; preserva utilizadores, publicações e Stories existentes.
# ============================================================
_ZYRA_V571_INIT_PREVIOUS = init_db
def init_db():
    _ZYRA_V571_INIT_PREVIOUS()
    with connect_db() as db:
        cols={r['name'] for r in db.execute('PRAGMA table_info(social_stories)').fetchall()}
        if 'page_id' not in cols:
            db.execute('ALTER TABLE social_stories ADD COLUMN page_id INTEGER')
        db.execute('CREATE INDEX IF NOT EXISTS idx_social_stories_page_expiry ON social_stories(page_id,expires_at DESC)')

_ZYRA_V571_GET_PREVIOUS = ZYRAHandler.do_GET
def _zyra_v571_get(self):
    from urllib.parse import urlparse, parse_qs
    parsed=urlparse(self.path)
    if parsed.path == '/api/social/stories':
        user=self.current_user()
        if not user:
            self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        with connect_db() as db:
            rows=db.execute('''
              SELECT s.id,s.user_id,s.page_id,s.body,s.media_data,s.media_type,s.created_at,
                     COALESCE(pg.name,u.name) AS name,
                     CASE WHEN s.page_id IS NOT NULL THEN pg.avatar ELSE
                       (SELECT state_json FROM user_states st WHERE st.user_id=s.user_id) END AS profile_state,
                     (SELECT COUNT(*) FROM social_story_views v WHERE v.story_id=s.id) AS views,
                     EXISTS(SELECT 1 FROM social_story_views v WHERE v.story_id=s.id AND v.user_id=?) AS viewed
              FROM social_stories s JOIN auth_users u ON u.id=s.user_id
              LEFT JOIN zyra_pages pg ON pg.id=s.page_id
              WHERE s.expires_at>? AND (
                (s.page_id IS NOT NULL AND (pg.privacy='public' OR EXISTS(SELECT 1 FROM zyra_page_members pm WHERE pm.page_id=pg.id AND pm.user_id=?)))
                OR (s.page_id IS NULL AND (s.user_id=? OR s.audience='public' OR (s.audience='friends' AND EXISTS(
                  SELECT 1 FROM friendships f WHERE (f.user_low=? AND f.user_high=s.user_id) OR (f.user_high=? AND f.user_low=s.user_id)))))
              ) ORDER BY s.created_at DESC LIMIT 100
            ''',(user['id'],time.time(),user['id'],user['id'],user['id'],user['id'])).fetchall()
        items=[]
        for row in rows:
            item=dict(row)
            try:
                state=item.pop('profile_state') or ''
                item['avatar']=state if item.get('page_id') else json.loads(state or '{}').get('avatar','')
            except (TypeError,ValueError): item['avatar']=''
            if item.get('page_id'):
                # ID sintético apenas para agrupar histórias de Página sem colidir com IDs de utilizador.
                item['user_id']=-int(item['page_id']); item['is_page_story']=True
            items.append(item)
        self.send_json(200,{'stories':items}); return
    return _ZYRA_V571_GET_PREVIOUS(self)
ZYRAHandler.do_GET=_zyra_v571_get

_ZYRA_V571_POST_PREVIOUS = ZYRAHandler.do_POST
def _zyra_v571_post(self):
    if self.path == '/api/social/stories/create':
        user=self.current_user()
        if not user:
            self.send_json(401,{'error':'Inicia sessão para continuar.'}); return
        try:
            raw=self.rfile.read(int(self.headers.get('Content-Length','0')))
            payload=json.loads(raw.decode('utf-8') or '{}')
        except Exception as e:
            self.send_json(400,{'error':str(e)}); return
        page_id=payload.get('page_id') or payload.get('acting_page_id')
        if page_id:
            body=str(payload.get('text','')).strip()[:500]
            media=str(payload.get('media',''))
            media_type=str(payload.get('media_type','text'))
            if media and (not media.startswith('data:image/') or len(media)>8*1024*1024):
                self.send_json(400,{'error':'Imagem da história inválida ou demasiado grande.'}); return
            if not body and not media:
                self.send_json(400,{'error':'Adiciona texto ou uma fotografia à história.'}); return
            with connect_db() as db:
                page=_zyra_v558_page_member(db,page_id,user['id'])
                if not page:
                    self.send_json(403,{'error':'Não tens permissão para publicar histórias nesta Página.'}); return
                cur=db.execute('INSERT INTO social_stories(user_id,page_id,body,media_data,media_type,audience,created_at,expires_at) VALUES(?,?,?,?,?,?,?,?)',
                    (user['id'],int(page_id),body,media,media_type,'public',time.time(),time.time()+86400))
            self.send_json(201,{'ok':True,'story_id':cur.lastrowid,'page_id':int(page_id)}); return
        self.rfile=_zyra_io.BytesIO(raw)
        return _ZYRA_V571_POST_PREVIOUS(self)
    return _ZYRA_V571_POST_PREVIOUS(self)
ZYRAHandler.do_POST=_zyra_v571_post

_ZYRA_V571_IDENTITY_UI = r"""
<style id="zyra-v571-identity-ui">
body.zyra-acting-as-page #home .composer .avatar{border-color:#ed35c7;box-shadow:0 0 0 2px #8b20ff55}
body.zyra-acting-as-page #home .composer input{border-color:#8b35c5}
.zyra-v571-identity-chip{display:inline-flex;align-items:center;gap:6px;margin-left:6px;padding:3px 8px;border:1px solid #7d3b9d;border-radius:20px;color:#e8c7ff;font-size:10px;vertical-align:middle}
</style>
<script id="zyra-v571-identity-script">
(function(){
 if(window.__zyraV571Identity)return;window.__zyraV571Identity=true;
 const $=id=>document.getElementById(id),activeId=()=>Number(localStorage.getItem('zyra_active_page_id')||0)||0;
 const esc=s=>String(s??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
 let pages=[];
 async function refresh(){try{const r=await window.socialRequest('/api/social/pages/mine');pages=Array.isArray(r.pages)?r.pages:[]}catch(e){pages=[]}return pages}
 function activePage(){return pages.find(p=>Number(p.id)===activeId())||null}
 function setFace(el,src,name){if(!el)return;el.innerHTML=src?'<img src="'+esc(src)+'" alt="">':esc((name||'Z').trim().charAt(0).toUpperCase()||'Z')}
 function paint(){
   const pg=activePage(),u=window.currentUser||{},src=pg?.avatar||u.avatar||window.data?.avatar||'',name=pg?.name||u.name||'Z';
   const mini=$('miniAvatar');setFace(mini,src,name);
   const composer=document.querySelector('#home .composer');
   if(composer){const av=composer.querySelector('.avatar');if(av)setFace(av,src,name);}
   const input=$('quickPostText');if(input)input.placeholder=pg?'Publicar como '+pg.name+'...':'O que queres partilhar hoje?';
   document.body.classList.toggle('zyra-acting-as-page',!!pg);
   document.body.dataset.zyraActivePage=pg?String(pg.id):'';
   const identityBtn=document.querySelector('.topactions .zyraIdentityTab');
   if(identityBtn){const face=identityBtn.querySelector('.zyraIdentityTabFace');setFace(face,src,name);identityBtn.title='A utilizar '+name;}
 }
 async function selectIdentity(id){
   id=Number(id)||0;await refresh();
   if(id&&!pages.some(p=>Number(p.id)===id)){window.toast?.('Não tens permissão para gerir esta Página.');return false;}
   if(id)localStorage.setItem('zyra_active_page_id',String(id));else localStorage.removeItem('zyra_active_page_id');
   // Atualiza também os estados lexicais dos seletores antigos, sem depender deles para as chamadas API.
   try{if(typeof window.zyraSetPageIdentity==='function'){const ok=await window.zyraSetPageIdentity(id);if(ok===false){if(id)localStorage.setItem('zyra_active_page_id',String(id));else localStorage.removeItem('zyra_active_page_id');}}}catch(e){console.warn('Identity setter legacy:',e)}
   await refresh();paint();
   document.querySelectorAll('.zyraIdentityPopover,.zyra-v568-identity-sheet').forEach(x=>x.classList.remove('open'));
   if(typeof window.go==='function')window.go('home');
   await new Promise(r=>setTimeout(r,60));
   if(typeof window.loadSocialFeed==='function')await window.loadSocialFeed(true);
   if(typeof window.loadStories==='function')await window.loadStories();
   paint();window.scrollTo({top:0,behavior:'smooth'});
   window.toast?.(id?'Feed aberto como Página.':'Voltaste ao Feed do perfil.');return true;
 }
 window.zyraSelectIdentityV571=selectIdentity;
 // Último wrapper: a identidade é sempre lida do localStorage no momento de cada pedido,
 // evitando variáveis antigas que ficavam presas ao perfil pessoal.
 const previousRequest=window.socialRequest;
 if(typeof previousRequest==='function'&&!previousRequest.__zyraV571){
   const wrapped=function(url,method='GET',data){
     const raw=String(url||''),base=raw.split('?')[0],m=String(method||'GET').toUpperCase(),id=activeId();
     if(m==='GET'&&base==='/api/social/feed'){
       const parts=raw.split('?'),params=new URLSearchParams(parts.slice(1).join('?'));
       params.delete('acting_page_id');if(id)params.set('acting_page_id',String(id));
       url=base+(params.toString()?'?'+params.toString():'');
     }
     if(m!=='GET'&&id&&['/api/social/posts','/api/social/loops','/api/social/reaction','/api/social/like','/api/social/comment','/api/social/reply','/api/social/posts/share','/api/social/stories/create'].includes(base))data={...(data||{}),page_id:id};
     return previousRequest.call(this,url,method,data);
   };wrapped.__zyraV571=true;window.socialRequest=wrapped;
 }
 // Captura todas as versões do seletor que existiram nas versões anteriores.
 document.addEventListener('click',async ev=>{
   const choice=ev.target.closest('.zyraIdentityChoice[data-choice],.zyraIdentityChoice[data-id],.zyra-v568-identity-option[data-identity-id]');if(!choice)return;
   const raw=choice.dataset.identityId??choice.dataset.choice??choice.dataset.id;
   if(raw===undefined)return;
   ev.preventDefault();ev.stopPropagation();ev.stopImmediatePropagation();
   await selectIdentity(Number(raw)||0);
 },true);
 // Menu ⋯ e ações de gestão: delegação resiliente mesmo após o HTML do perfil ser recriado.
 document.addEventListener('click',ev=>{
   const menu=ev.target.closest('.zyra-page-menu');
   if(menu){ev.preventDefault();ev.stopPropagation();if(typeof window.zyraPageToggleMenu52353==='function')window.zyraPageToggleMenu52353();else{const panel=$('zyraPageMenuPanel52353');if(panel)panel.hidden=!panel.hidden;}return;}
   const pro=ev.target.closest('.zyra-v570-pro-panel');
   if(pro){ev.preventDefault();ev.stopPropagation();if(typeof window.openZYRAPageStudio52352==='function')window.openZYRAPageStudio52352();else window.toast?.('Painel profissional indisponível.');}
 },true);
 // As histórias próprias da Página são agrupadas como identidade da Página, não como história pessoal.
 const oldLoadStories=window.loadStories;
 if(typeof oldLoadStories==='function'&&!oldLoadStories.__zyraV571){
   const wrapped=async function(){await oldLoadStories.apply(this,arguments);const pg=activePage();const own=document.querySelector('#stories .story-own strong');if(own&&pg)own.textContent='História da Página';};wrapped.__zyraV571=true;window.loadStories=wrapped;
 }
 const oldOpenStoryCreate=window.openStoryCreate;
 if(typeof oldOpenStoryCreate==='function'&&!oldOpenStoryCreate.__zyraV571){const wrapped=function(){oldOpenStoryCreate.apply(this,arguments);const pg=activePage();const t=$('storyText');if(t)t.placeholder=pg?'O que queres partilhar pela Página durante 24 horas?':'O que queres partilhar durante 24 horas?';};wrapped.__zyraV571=true;window.openStoryCreate=wrapped;}
 const oldGo=window.go;if(typeof oldGo==='function'&&!oldGo.__zyraV571){const wrapped=function(id){const r=oldGo.apply(this,arguments);if(id==='home')setTimeout(paint,0);if(id==='profile'&&activeId()){const pg=activePage();if(pg&&typeof window.openZYRAPageAdvanced52352==='function')setTimeout(()=>window.openZYRAPageAdvanced52352(pg.id),0);}return r;};wrapped.__zyraV571=true;window.go=wrapped;}
 async function boot(){await refresh();const id=activeId();if(id&&!pages.some(p=>Number(p.id)===id)){localStorage.removeItem('zyra_active_page_id')}paint();}
 document.addEventListener('DOMContentLoaded',boot);if(document.readyState!=='loading')boot();window.addEventListener('zyra:login',boot);
})();
</script>
"""
HTML = HTML.replace('</body></html>', _ZYRA_V571_IDENTITY_UI + '</body></html>', 1)
HTML = re.sub(r'<title>ZYRA — [^<]+</title>', '<title>ZYRA — V5.23.71</title>', HTML, count=1)
