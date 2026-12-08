#!/usr/bin/env python3
"""Kestrel v0.5.9 — Expandable Results + Bugfixes."""
import sys, os, subprocess, platform, shutil, time
from pathlib import Path

APP_DIR = Path.home() / ".kestrel"
APP_NAME = "Kestrel"
APP_VERSION = "0.5.9"
MIN_PY = (3, 9)

CONFIG_PY = r'''import json
from pathlib import Path
CFG = Path.home() / ".kestrel" / "config.json"
DEFAULT = {
  "language":"ru","api_key":"","theme":"dark","accent":"#00d4aa",
  "city": "",
  "features":{"heuristics":True,"virustotal":True,"auto_quarantine":False,
    "notifications":True,"sound_alerts":False,"verbose_log":False,
    "watcher":True,"tray_icon":True,"dynamic_island":True,"start_minimized":False},
  "scan":{"max_size_mb":50,"recursive":True,"skip_exts":[".log",".tmp",".cache"]},
  "island":{"position":"top-center","auto_hide":True,"show_on_scan_only":False,
    "opacity":85,"expanded":False,"apps":[],"show_stats":True,"show_weather":True,
    "auto_width":True,"w_collapsed":320,"h_collapsed":48,"w_expanded":400,"h_expanded":500},
  "accelerator":{"boost_priority":"high","kill_bloat":False,
    "free_ram_on_boost":True,"enabled":False,
    "bloat_processes":["msedge","chrome","firefox","OneDrive","Teams","Discord","Spotify"]},
  "graphics_profiles": [],
  "watcher_paths":[],"autostart":False,"first_run":True,
  "corner_radius":12,
  "update":{"url":"https://raw.githubusercontent.com/v2211237-droid/Kestrel/main/version.json",
    "auto_check":True,"interval_min":60},
}
class Config:
    def __init__(self):
        CFG.parent.mkdir(parents=True, exist_ok=True); self.data = self._load()
    def _load(self):
        if CFG.exists():
            try: return self._merge(json.loads(json.dumps(DEFAULT)), json.loads(CFG.read_text("utf-8")))
            except Exception: pass
        return json.loads(json.dumps(DEFAULT))
    def _merge(self, b, o):
        for k,v in o.items():
            if k in b and isinstance(b[k],dict) and isinstance(v,dict): self._merge(b[k],v)
            else: b[k]=v
        return b
    def save(self): CFG.write_text(json.dumps(self.data,indent=2,ensure_ascii=False),"utf-8")
    def get(self,*k,default=None):
        d=self.data
        for x in k:
            if not isinstance(d,dict) or x not in d: return default
            d=d[x]
        return d
    def set(self,*k,value):
        d=self.data
        for x in k[:-1]: d=d.setdefault(x,{})
        d[k[-1]]=value
'''

I18N_PY = r'''T = {
"ru":{"app_name":"Kestrel","tagline":"Антивирус нового поколения · by @Dan_iks tg",
"welcome_title":"Добро пожаловать","welcome_subtitle":"Быстрая настройка",
"language":"Язык","city_label":"Ваш город (для погоды)","city_hint":"Например: Moscow, London",
"api_key_label":"VirusTotal API-ключ","api_key_hint":"Оставьте пустым для локальной работы",
"get_key":"Получить ключ бесплатно","finish":"Начать работу","skip":"Пропустить",
"scan_file":"Сканировать файл","scan_folder":"Сканировать папку","settings":"Настройки","stop":"Стоп",
"drop_hint":"Перетащите файлы сюда","drop_subhint":"или используйте кнопки выше",
"ready":"Готов","scanning":"Сканирование","results":"Результаты","log":"Журнал",
"file":"Файл","verdict":"Вердикт","threats_count":"Обнаружения","threat_details":"Детали","path":"Путь",
"clean":"Чисто","suspicious":"Подозрительно","malicious":"Опасно","clear":"Очистить",
"settings_title":"Настройки","tab_general":"Общее","tab_features":"Функции","tab_vt":"VirusTotal",
"tab_scan":"Сканирование","tab_island":"Остров","tab_accel":"Ускоритель","tab_graphics":"Графика",
"tab_updates":"Обновления","tab_about":"О программе",
"theme":"Тема","theme_dark":"Тёмная","theme_light":"Светлая","theme_glass":"Стекло",
"accent":"Цвет интерфейса (акцент)","pick_color":"Выбрать цвет","custom_color":"Свой цвет",
"autostart":"Запуск с системой",
"corner_radius":"Скругление углов",
"uninstall":"🗑 Удалить Kestrel с ПК",
"uninstall_confirm_title":"Удаление Kestrel",
"uninstall_confirm":"Удалить Kestrel с этого компьютера?\n\nБудут удалены: файлы приложения, настройки и автозапуск.\nДействие необратимо.",
"uninstall_yes":"Удалить","uninstall_no":"Отмена",
"upd_auto":"Автопроверка обновлений","upd_interval":"Интервал проверки",
"upd_min":"мин","upd_check":"Проверить обновления",
"upd_checking":"Проверяю обновления...",
"upd_latest":"У вас последняя версия","upd_new":"Доступно обновление",
"upd_new_sub":"Kestrel {v} готов к установке. Скачать и обновиться сейчас?",
"upd_download":"Скачать и установить","upd_later":"Позже",
"upd_downloading":"Скачиваю обновление...",
"upd_fail":"Не удалось проверить обновления",
"feat_heuristics":"Локальная эвристика","feat_virustotal":"VirusTotal",
"feat_auto_quarantine":"Авто-карантин","feat_notifications":"Уведомления в острове",
"feat_sound_alerts":"Звуки","feat_verbose_log":"Подробный журнал",
"feat_watcher":"Слежение за папками","feat_tray_icon":"Иконка в трее",
"feat_dynamic_island":"Динамический остров","feat_start_minimized":"Запуск свёрнутым",
"api_key_field":"API-ключ","test_connection":"Проверить","test_ok":"Ключ верный","test_fail":"Неверный ключ",
"max_size":"Макс. размер (МБ)","recursive":"Рекурсивно",
"save":"Сохранить","cancel":"Отмена","ok":"OK",
"island_pos":"Позиция","island_top":"Сверху","island_bottom":"Снизу",
"island_autohide":"Автоскрытие","island_only_scan":"Только при сканировании",
"island_opacity":"Прозрачность","island_apps":"Приложения",
"island_add_app":"Добавить приложение","island_show_stats":"Показывать CPU/RAM",
"island_show_weather":"Показывать погоду","island_auto_width":"Автоширина (по размеру текста)",
"island_size":"Размеры острова","island_w_c":"Ширина (свернут)","island_h_c":"Высота (свернут)",
"island_w_e":"Ширина (развернут)","island_h_e":"Высота (развернут)",
"accel_boost":"Ускоритель","accel_on":"ВКЛ","accel_off":"ВЫКЛ",
"accel_now":"⚡ Буст сейчас","accel_free_ram":"Освободить RAM","accel_kill_bloat":"Закрыть bloat",
"accel_shaders":"Шейдеры","accel_clear":"Очистить","accel_detect":"Обнаружить",
"graph_add":"Добавить игру","graph_name":"Название","graph_path":"Путь к exe",
"graph_preset":"Пресет графики",
"graph_rtx":"Трассировка лучей (Ray Tracing)","graph_rtx_desc":"Реалистичное освещение и тени. Требует мощную видеокарту.",
"graph_dlss":"DLSS / FSR","graph_dlss_desc":"ИИ-масштабирование. Повышает FPS.",
"graph_args":"Доп. аргументы запуска","graph_launch":"Запустить с настройками",
"about_text":"Kestrel 0.5.9 — открытый антивирус · by @Dan_iks tg.",
"quit":"Выход","show":"Показать","weather":"Погода","loading":"Загрузка...",
"scan_started":"Сканирование начато","scan_done":"Готово","error":"Ошибка",
"remove":"Удалить","notifications":"Уведомления","no_notifications":"Нет уведомлений",
"preset_none":"Нету", "preset_low":"Низкие", "preset_med":"Средние", "preset_high":"Высокие", "preset_ultra":"Ультра",
"game_running":"Игра запущена", "quick_actions":"Быстрые действия",
"new_download":"Новый файл","check_file":"Проверить этот файл?","yes":"Да","no":"Нет",
"scan_now":"Сканировать сейчас", "local_heuristics":"Локальная эвристика",
"expand":"Развернуть", "collapse":"Свернуть"},
"en":{"app_name":"Kestrel","tagline":"Next-generation antivirus · by @Dan_iks tg",
"welcome_title":"Welcome","welcome_subtitle":"Quick setup",
"language":"Language","city_label":"Your city (for weather)","city_hint":"e.g. New York, Tokyo",
"api_key_label":"VirusTotal API key","api_key_hint":"Leave empty to work offline",
"get_key":"Get free key","finish":"Get started","skip":"Skip",
"scan_file":"Scan file","scan_folder":"Scan folder","settings":"Settings","stop":"Stop",
"drop_hint":"Drop files here","drop_subhint":"or use buttons above",
"ready":"Ready","scanning":"Scanning","results":"Results","log":"Log",
"file":"File","verdict":"Verdict","threats_count":"Detections","threat_details":"Details","path":"Path",
"clean":"Clean","suspicious":"Suspicious","malicious":"Malicious","clear":"Clear",
"settings_title":"Settings","tab_general":"General","tab_features":"Features","tab_vt":"VirusTotal",
"tab_scan":"Scan","tab_island":"Island","tab_accel":"Accelerator","tab_graphics":"Graphics",
"tab_updates":"Updates","tab_about":"About",
"theme":"Theme","theme_dark":"Dark","theme_light":"Light","theme_glass":"Glass",
"accent":"UI accent color","pick_color":"Pick color","custom_color":"Custom",
"autostart":"Start with system",
"corner_radius":"Corner radius",
"uninstall":"🗑 Uninstall Kestrel",
"uninstall_confirm_title":"Uninstall Kestrel",
"uninstall_confirm":"Remove Kestrel from this computer?\n\nThis deletes: app files, settings and autostart.\nThis action cannot be undone.",
"uninstall_yes":"Uninstall","uninstall_no":"Cancel",
"upd_auto":"Auto-check for updates","upd_interval":"Check interval",
"upd_min":"min","upd_check":"Check for updates",
"upd_checking":"Checking for updates...",
"upd_latest":"You are up to date","upd_new":"Update available",
"upd_new_sub":"Kestrel {v} is ready to install. Download and update now?",
"upd_download":"Download and install","upd_later":"Later",
"upd_downloading":"Downloading update...",
"upd_fail":"Could not check for updates",
"feat_heuristics":"Local heuristics","feat_virustotal":"VirusTotal",
"feat_auto_quarantine":"Auto-quarantine","feat_notifications":"Island notifications",
"feat_sound_alerts":"Sounds","feat_verbose_log":"Verbose log",
"feat_watcher":"Folder watcher","feat_tray_icon":"Tray icon",
"feat_dynamic_island":"Dynamic Island","feat_start_minimized":"Start minimized",
"api_key_field":"API key","test_connection":"Test","test_ok":"Key valid","test_fail":"Invalid key",
"max_size":"Max size (MB)","recursive":"Recursive",
"save":"Save","cancel":"Cancel","ok":"OK",
"island_pos":"Position","island_top":"Top","island_bottom":"Bottom",
"island_autohide":"Auto-hide","island_only_scan":"Only during scan",
"island_opacity":"Opacity","island_apps":"Apps",
"island_add_app":"Add App","island_show_stats":"Show CPU/RAM",
"island_show_weather":"Show weather","island_auto_width":"Auto width (fit text)",
"island_size":"Island Size","island_w_c":"Width (collapsed)","island_h_c":"Height (collapsed)",
"island_w_e":"Width (expanded)","island_h_e":"Height (expanded)",
"accel_boost":"Accelerator","accel_on":"ON","accel_off":"OFF",
"accel_now":"⚡ Boost now","accel_free_ram":"Free RAM","accel_kill_bloat":"Kill bloat",
"accel_shaders":"Shaders","accel_clear":"Clear","accel_detect":"Detect",
"graph_add":"Add game","graph_name":"Name","graph_path":"Exe path",
"graph_preset":"Graphics Preset",
"graph_rtx":"Ray Tracing","graph_rtx_desc":"Realistic lighting.",
"graph_dlss":"DLSS / FSR","graph_dlss_desc":"AI upscaling.",
"graph_args":"Launch arguments","graph_launch":"Launch with settings",
"about_text":"Kestrel 0.5.9 — open antivirus · by @Dan_iks tg.",
"quit":"Quit","show":"Show","weather":"Weather","loading":"Loading...",
"scan_started":"Scan started","scan_done":"Done","error":"Error",
"remove":"Remove","notifications":"Notifications","no_notifications":"No notifications",
"preset_none":"None", "preset_low":"Low", "preset_med":"Medium", "preset_high":"High", "preset_ultra":"Ultra",
"game_running":"Game running", "quick_actions":"Quick Actions",
"new_download":"New file","check_file":"Scan this file?","yes":"Yes","no":"No",
"scan_now":"Scan now", "local_heuristics":"Local heuristics",
"expand":"Expand", "collapse":"Collapse"},
}
class I18n:
    def __init__(self,lang="ru"): self.lang=lang if lang in T else "ru"
    def __call__(self,k): return T.get(self.lang,{}).get(k,k)
    def set_lang(self,l): self.lang=l if l in T else "ru"
'''

ENGINE_PY = r'''import hashlib, math, re, os, shutil, json, urllib.request, urllib.parse, subprocess
from dataclasses import dataclass, field
from pathlib import Path

STRONG=[rb"VirtualAllocEx",rb"WriteProcessMemory",rb"CreateRemoteThread",rb"SetWindowsHookEx",
    rb"GetAsyncKeyState",rb"URLDownloadToFile",rb"WinExec",rb"-EncodedCommand",
    rb"FromBase64String",rb"IEX\s*\(",rb"Invoke-Expression",rb"Mimikatz"]
WEAK=[rb"cmd\.exe",rb"reg\s+add",rb"vssadmin\s+delete",rb"bcdedit",rb"schtasks"]
DOUBLE=re.compile(r"\.(?:pdf|docx?|xlsx?|jpe?g|png|txt|zip)\.(?:exe|scr|bat|cmd|ps1|vbs|js|jar)$",re.I)

_WEATHER_CACHE={"data":None,"ts":0}

@dataclass
class HResult:
    score:int=0; verdict:str="CLEAN"; reasons:list=field(default_factory=list)

def shannon(d):
    if not d: return 0.0
    f=[0]*256
    for b in d: f[b]+=1
    n=len(d)
    return -sum((c/n)*math.log2(c/n) for c in f if c)

def analyze_heuristics(path,max_read=4*1024*1024):
    r=HResult(); p=Path(path)
    if not p.is_file(): return r
    if DOUBLE.search(p.name): r.score+=40; r.reasons.append("Двойное расширение")
    try: head=p.open("rb").read(max_read)
    except OSError: return r
    if shannon(head[:65536])>7.5 and len(head)>4096: r.score+=20; r.reasons.append("Высокая энтропия")
    if head[:2]==b"MZ":
        try:
            import pefile
            pe=pefile.PE(data=head,fast_load=True)
            pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
            imps={i.name.decode(errors="ignore") for e in getattr(pe,"DIRECTORY_ENTRY_IMPORT",[]) for i in e.imports if i.name}
            sus=imps&{"VirtualAllocEx","WriteProcessMemory","CreateRemoteThread","SetWindowsHookExA","GetAsyncKeyState","URLDownloadToFileA","WinExec"}
            if sus: r.score+=30; r.reasons.append("Подозрительные импорты")
        except Exception: pass
    for s in STRONG:
        if re.search(s,head,re.I): r.score+=15; r.reasons.append(s.decode(errors="ignore"))
    for s in WEAK:
        if re.search(s,head,re.I): r.score+=3
    r.score=min(100,r.score)
    r.verdict="MALICIOUS" if r.score>=60 else "SUSPICIOUS" if r.score>=25 else "CLEAN"
    return r

def sha256_of(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda:f.read(65536),b""): h.update(c)
    return h.hexdigest()

def vt_lookup(key,sha):
    try:
        import vt
        with vt.Client(key) as c: obj=c.get_object("/files/"+sha)
    except Exception as e: return {"found":False,"error":str(e)}
    s=obj.last_analysis_stats
    detections=[]
    try:
        results = obj.last_analysis_results
        if results:
            for eng, res in results.items():
                if res.get("category") in ("malicious", "suspicious"):
                    threat = res.get("result", "Unknown")
                    detections.append(f"{eng}: {threat}")
    except Exception: pass
    
    return {"found":True,"malicious":s.get("malicious",0),"suspicious":s.get("suspicious",0),
            "harmless":s.get("harmless",0),"undetected":s.get("undetected",0),"total":sum(s.values()),
            "detections": detections}

def list_processes():
    try:
        import psutil
        out=[]
        for p in psutil.process_iter(["pid","name","memory_info"]):
            try:
                i=p.info
                if i["name"]: out.append({"pid":i["pid"],"name":i["name"],
                    "mem_mb":round((i["memory_info"].rss if i["memory_info"] else 0)/1e6,1)})
            except Exception: pass
        return sorted(out,key=lambda x:-x["mem_mb"])
    except ImportError: return []

def boost_process(pid,priority="high"):
    try:
        import psutil
        p=psutil.Process(pid)
        pr={"high":psutil.HIGH_PRIORITY_CLASS,"normal":psutil.NORMAL_PRIORITY_CLASS,
            "realtime":psutil.REALTIME_PRIORITY_CLASS}.get(priority,psutil.HIGH_PRIORITY_CLASS)
        try: p.nice(pr)
        except Exception: pass
        return True
    except Exception as e: return str(e)

def free_ram():
    n=0
    try:
        import psutil, ctypes
        for p in psutil.process_iter(["pid"]):
            try:
                pid=p.info["pid"]
                if pid==os.getpid(): continue
                h=ctypes.windll.kernel32.OpenProcess(0x1F0FFF,False,pid)
                if h: ctypes.windll.psapi.EmptyWorkingSet(h); ctypes.windll.kernel32.CloseHandle(h); n+=1
            except Exception: pass
    except ImportError: pass
    return n

def kill_bloat(names=None):
    names=names or ["msedge","chrome","firefox","OneDrive","Teams","Discord","Spotify"]
    killed=[]
    try:
        import psutil
        for p in psutil.process_iter(["pid","name"]):
            try:
                nm=p.info["name"]
                if nm and nm.lower().replace(".exe","") in [x.lower() for x in names]:
                    p.terminate(); killed.append(nm)
            except Exception: pass
    except ImportError: pass
    return killed

def detect_shader_paths():
    paths=[]
    if os.name!="nt": return paths
    la=os.environ.get("LOCALAPPDATA","")
    pf=os.environ.get("PROGRAMDATA","")
    for p,n in [
        (la+"\\NVIDIA\\DXCache","NVIDIA DXCache"),(la+"\\NVIDIA\\GLCache","NVIDIA GLCache"),
        (la+"\\NVIDIA\\NV_Cache","NVIDIA NV Cache"),
        (la+"\\AMD\\DxCache","AMD DxCache"),(la+"\\AMD\\DxcCache","AMD DxcCache"),
        (la+"\\AMD\\GLCache","AMD GLCache"),
        (la+"\\D3DSCache","D3D Shader Cache"),
        (la+"\\Temp\\NVIDIA Corporation","Temp NV"),
        (pf+"\\NVIDIA Corporation\\NV_Cache","NVIDIA Driver Cache")
    ]:
        if os.path.isdir(p): paths.append({"path":p,"label":n,"size_mb":_dir_size(p)})
    return paths

def _dir_size(p):
    t=0
    try:
        for r,_,fs in os.walk(p):
            for f in fs:
                try: t+=os.path.getsize(os.path.join(r,f))
                except Exception: pass
    except Exception: pass
    return round(t/1e6,1)

def clear_folder(p):
    try:
        for item in os.listdir(p):
            ip=os.path.join(p,item)
            try:
                if os.path.isfile(ip) or os.path.islink(ip): os.remove(ip)
                elif os.path.isdir(ip): shutil.rmtree(ip,ignore_errors=True)
            except Exception: pass
        return True
    except Exception as e: return str(e)

def get_pc_stats():
    try:
        import psutil
        return {"cpu": psutil.cpu_percent(interval=None), "ram": psutil.virtual_memory().percent}
    except Exception: return {"cpu": 0, "ram": 0}

def get_weather(city=None, force=False):
    import time
    if not force and _WEATHER_CACHE["data"] and time.time()-_WEATHER_CACHE["ts"]<900:
        return _WEATHER_CACHE["data"]
    try:
        base_url = "https://wttr.in/"
        if city and city.strip(): base_url += urllib.parse.quote(city.strip()) + "?format=j1&lang=ru"
        else: base_url += "?format=j1&lang=ru"
        req=urllib.request.Request(base_url, headers={"User-Agent":"curl/7.68"})
        with urllib.request.urlopen(req,timeout=7) as r: data=json.loads(r.read().decode("utf-8"))
        cur=data["current_condition"][0]
        desc=cur["lang_ru"][0]["value"] if cur.get("lang_ru") else cur["weatherDesc"][0]["value"]
        out={"temp":cur["temp_C"]+"°C","feels":cur["FeelsLikeC"]+"°C",
             "desc":desc,"humidity":cur["humidity"]+"%",
             "wind":cur["windspeedKmph"]+" км/ч","icon":_wicon(cur["weatherCode"]),
             "city":data["nearest_area"][0]["areaName"][0]["value"]}
        _WEATHER_CACHE["data"]=out; _WEATHER_CACHE["ts"]=time.time()
        return out
    except Exception: return _WEATHER_CACHE["data"]

def _wicon(c):
    try: c=int(c)
    except Exception: return "🌡️"
    if c==113: return "☀️"
    if c==116: return "⛅"
    if c in (119,122): return "☁️"
    if c in (143,248,260): return "🌫️"
    if c in (200,386,389,392,395): return "⛈️"
    if c in (179,182,185,227,230,320,323,326,329,332,335,338,368,371,374,377): return "❄️"
    if c in (176,263,266,293,296,299,302,305,308,353,356,359): return "🌧️"
    return "🌡️"

def launch_game_with_settings(path, preset, rtx, dlss, args):
    cmd = f'"{path}"'
    if rtx: cmd += " -rtx"
    if dlss: cmd += " -dlss"
    if args: cmd += " " + args
    try: subprocess.Popen(cmd, shell=True)
    except Exception: pass
'''

MAIN_PY = r'''"""Kestrel v0.5.9 — Expandable Results + Bugfixes."""
import sys, os, math, traceback, ctypes, json, subprocess, time, threading
import urllib.request, urllib.parse, tempfile
from pathlib import Path
from datetime import datetime

LOG = Path(__file__).parent / "kestrel.log"
APP_V = "0.5.9"
DEFAULT_UPD_URL = "https://raw.githubusercontent.com/v2211237-droid/Kestrel/main/version.json"
def _log(m):
    try:
        with open(LOG,"a",encoding="utf-8") as f: f.write(f"[{datetime.now().isoformat()}] {m}\n")
    except Exception: pass

try:
    sys.path.insert(0,str(Path(__file__).parent))
    if sys.platform=="win32":
        try: ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Kestrel.AntiVirus.0.5.9")
        except Exception: pass

    from PyQt6.QtWidgets import (
        QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QGridLayout,
        QPushButton,QLabel,QHeaderView, QTreeWidget, QTreeWidgetItem,
        QFileDialog,QProgressBar,QTextEdit,QTabWidget,QDialog,
        QLineEdit,QComboBox,QCheckBox,QSpinBox,QColorDialog,QMessageBox,
        QFrame,QScrollArea,QListWidget,QListWidgetItem,QSystemTrayIcon,QMenu,
        QSlider,QFileIconProvider,
    )
    from PyQt6.QtCore import (Qt,QThread,pyqtSignal,QTimer,QPropertyAnimation,
        QVariantAnimation,QRect,QPoint,QSize,QEasingCurve,QFileInfo,QEvent,QStandardPaths)
    from PyQt6.QtGui import (QIcon,QColor,QFont,QPixmap,QAction,QPainter,
        QPainterPath,QBrush,QLinearGradient,QCursor)

    from config import Config
    from i18n import I18n
    from engine import (analyze_heuristics,sha256_of,vt_lookup,list_processes,
        boost_process,free_ram,kill_bloat,detect_shader_paths,clear_folder,
        get_weather, get_pc_stats, launch_game_with_settings)

    _log("Imports OK")
    ICON_PNG = Path(__file__).parent/"icon.png"
    ICON_ICO = Path(__file__).parent/"icon.ico"
    ICON = ICON_ICO if ICON_ICO.exists() else ICON_PNG

    CREDIT = "by @Dan_iks tg"

    def apply_acrylic(widget, enable=True):
        if sys.platform!="win32": return
        try:
            hwnd=int(widget.winId())
            class _AP(ctypes.Structure):
                _fields_=[("AccentState",ctypes.c_int),("AccentFlags",ctypes.c_int),
                          ("GradientColor",ctypes.c_uint),("AnimationId",ctypes.c_int)]
            class _WCA(ctypes.Structure):
                _fields_=[("Unknown1",ctypes.c_int),("Unknown2",ctypes.c_int),
                          ("AccentPolicy",ctypes.POINTER(_AP)),("Size",ctypes.c_int)]
            ap=_AP()
            ap.AccentState=4 if enable else 0
            ap.AccentFlags=2
            ap.GradientColor=0x8C000000 if enable else 0
            wca=_WCA(); wca.AccentPolicy=ctypes.pointer(ap); wca.Size=ctypes.sizeof(ap)
            u=ctypes.windll.user32
            u.SetWindowCompositionAttribute.argtypes=[ctypes.c_void_p,ctypes.POINTER(_WCA)]
            u.SetWindowCompositionAttribute(hwnd,ctypes.byref(wca))
        except Exception as e: _log(f"acrylic: {e}")

    def _ver_newer(a,b):
        try:
            return tuple(int(x) for x in a.split(".")) > tuple(int(x) for x in b.split("."))
        except Exception: return False

    class UpdateChecker(QThread):
        found=pyqtSignal(str,str)
        status=pyqtSignal(str)
        def __init__(self, url):
            super().__init__(); self.url=url
        def run(self):
            try:
                req=urllib.request.Request(self.url, headers={"User-Agent":"Kestrel/"+APP_V})
                with urllib.request.urlopen(req, timeout=10) as r:
                    data=json.loads(r.read().decode("utf-8"))
                latest=data.get("version",""); dl=data.get("url","")
                if latest and dl and _ver_newer(latest,APP_V): self.found.emit(latest,dl)
                else: self.status.emit("latest")
            except Exception as e: self.status.emit("error: "+str(e))

    class UpdateDownloader(QThread):
        downloaded=pyqtSignal(str)
        failed=pyqtSignal(str)
        def __init__(self, url):
            super().__init__(); self.url=url
        def run(self):
            try:
                tmp=Path(tempfile.gettempdir())/"kestrel_update_install.py"
                req=urllib.request.Request(self.url, headers={"User-Agent":"Kestrel/"+APP_V})
                with urllib.request.urlopen(req, timeout=120) as r:
                    tmp.write_bytes(r.read())
                if tmp.stat().st_size < 1024: self.failed.emit("file too small"); return
                self.downloaded.emit(str(tmp))
            except Exception as e: self.failed.emit(str(e))

    THEMES={
        "dark":{"bg":"#0a0e1a","surface":"#121829","surface2":"#1a2138","border":"#252e48",
            "text":"#e8eaf0","dim":"#8b93a8","danger":"#ff4757","warning":"#ffb020"},
        "light":{"bg":"#f5f7fb","surface":"#ffffff","surface2":"#f0f3f8","border":"#e1e6ee",
            "text":"#1a2332","dim":"#6b7280","danger":"#e74c3c","warning":"#f39c12"},
        "glass":{"bg":"transparent","surface":"rgba(30,38,60,90)","surface2":"rgba(45,55,85,70)",
            "border":"rgba(255,255,255,60)","text":"#ffffff","dim":"#a8b2c8",
            "danger":"#ff4757","warning":"#ffb020"},
    }

    def qss(theme,accent,corner_radius=12):
        t=THEMES[theme]
        if theme == "glass":
            base_bg = "background: transparent;"
            main_bg = "background: rgba(10, 14, 26, 90);"
        else:
            base_bg = f"background:{t['bg']};"
            main_bg = f"background:{t['bg']};"
        cr = f"{int(corner_radius)}px"

        return f"""
        QMainWindow {{ {base_bg} }}
        QDialog {{ {base_bg} }}
        QWidget#centralWidget {{ {main_bg} }}
        QWidget {{ color:{t['text']};font-family:'Segoe UI Variable','Segoe UI',sans-serif;font-size:13px; }}
        QLabel {{ background: transparent; }}
        QLabel#title {{ font-size:22px;font-weight:700; }}
        QLabel#sub {{ color:{t['dim']};font-size:12px; }}
        QLabel#cardT {{ font-size:13px;font-weight:600; }}
        QLabel#hint {{ color:{t['dim']};font-size:11px; }}
        QPushButton {{ background:{t['surface2']};color:{t['text']};border:1px solid {t['border']};border-radius:{cr};padding:9px 16px;font-weight:600; }}
        QPushButton:hover {{ border-color:{accent}; }}
        QPushButton#primary {{ background:{accent};color:#0a0e1a;border:none; }}
        QPushButton#primary:hover {{ background:{accent}cc; }}
        QPushButton#danger {{ background:{t['danger']};color:white;border:none; }}
        QPushButton#primary:disabled,QPushButton#danger:disabled {{ background:{t['border']};color:{t['dim']}; }}
        QLineEdit,QComboBox,QSpinBox {{ background:{t['surface2']};color:{t['text']};border:1px solid {t['border']};border-radius:{cr};padding:8px 12px; }}
        QLineEdit:focus,QComboBox:focus,QSpinBox:focus {{ border-color:{accent}; }}
        QComboBox QAbstractItemView {{ background:{t['surface2']};color:{t['text']}; }}
        
        QTreeWidget {{ background:{t['surface']};alternate-background-color:{t['surface2']};border:1px solid {t['border']};border-radius:{cr};color:{t['text']}; outline: none; }}
        QTreeWidget::item {{ padding: 6px; }}
        QTreeWidget::item:selected {{ background:{accent}40;color:{t['text']}; }}
        QTreeView::branch {{ background: transparent; }}
        
        QHeaderView::section {{ background:{t['surface2']};color:{t['dim']};border:none;border-bottom:1px solid {t['border']};padding:8px;font-weight:600;font-size:11px; }}
        QProgressBar {{ background:{t['surface2']};border:1px solid {t['border']};border-radius:{cr};text-align:center;height:22px;font-weight:600;color:{t['text']}; }}
        QProgressBar::chunk {{ background:{accent};border-radius:{cr}; }}
        QTextEdit {{ background:{t['surface']};color:{t['text']};border:1px solid {t['border']};border-radius:{cr};font-family:'Cascadia Code',monospace;font-size:12px;padding:8px; }}
        QTabWidget::pane {{ border:1px solid {t['border']};border-radius:{cr};background:{t['surface']}; }}
        QTabBar::tab {{ background:transparent;color:{t['dim']};padding:10px 18px;border:none;font-weight:600; }}
        QTabBar::tab:selected {{ color:{accent};border-bottom:2px solid {accent}; }}
        QCheckBox {{ spacing:8px; }}
        QCheckBox::indicator {{ width:18px;height:18px;border-radius:5px;border:1px solid {t['border']};background:{t['surface2']}; }}
        QCheckBox::indicator:checked {{ background:{accent};border-color:{accent}; }}
        QSlider::groove:horizontal {{ height:6px;background:{t['surface2']};border-radius:3px; }}
        QSlider::handle:horizontal {{ width:16px;height:16px;margin:-5px 0;border-radius:8px;background:{accent}; }}
        QFrame#card {{ background:{t['surface']};border:1px solid {t['border']};border-radius:{cr}; }}
        QScrollBar:vertical {{ background:transparent;width:8px; }}
        QScrollBar::handle:vertical {{ background:{t['border']};border-radius:4px;min-height:30px; }}
        QScrollBar::handle:vertical:hover {{ background:{accent}; }}
        QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{ height:0; }}
        QListWidget {{ background:{t['surface']};border:1px solid {t['border']};border-radius:{cr};color:{t['text']}; }}
        QListWidget::item:selected {{ background:{accent}40;color:{t['text']}; }}
        """

    def _autostart_paths():
        app_dir=Path(__file__).parent; py=sys.executable
        if sys.platform=="win32":
            pw=str(Path(py).parent/"pythonw.exe")
            if not Path(pw).exists(): pw=py
            return ("winreg","Kestrel",f'"{pw}" "{app_dir/"main.py"}"')
        path=Path.home()/".config/autostart/kestrel.desktop"
        content=(f"[Desktop Entry]\nType=Application\nName=Kestrel\n"
                 f'Exec="{py}" "{app_dir/"main.py"}"\nX-GNOME-Autostart-enabled=true\n')
        return ("desktop",str(path),content)
    def set_autostart(enabled):
        kind,key,payload=_autostart_paths()
        try:
            if kind=="winreg":
                import winreg
                rk=winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",0,winreg.KEY_SET_VALUE)
                if enabled: winreg.SetValueEx(rk,key,0,winreg.REG_SZ,payload)
                else:
                    try: winreg.DeleteValue(rk,key)
                    except FileNotFoundError: pass
                winreg.CloseKey(rk); return True
            if enabled:
                Path(key).parent.mkdir(parents=True,exist_ok=True)
                Path(key).write_text(payload,encoding="utf-8")
            else:
                if Path(key).exists(): Path(key).unlink()
            return True
        except Exception as e: _log(f"autostart: {e}"); return str(e)
    def is_autostart():
        kind,key,_=_autostart_paths()
        try:
            if kind=="winreg":
                import winreg
                rk=winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",0,winreg.KEY_READ)
                try: winreg.QueryValueEx(rk,key); winreg.CloseKey(rk); return True
                except FileNotFoundError: winreg.CloseKey(rk); return False
            return Path(key).exists()
        except Exception: return False

    def run_uninstall():
        app_dir=Path(__file__).parent
        if sys.platform=="win32":
            bat=Path(tempfile.gettempdir())/"kestrel_uninstall.bat"
            script=(
                "@echo off\r\n"
                "timeout /t 2 /nobreak >nul\r\n"
                'reg delete "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run" /v Kestrel /f >nul 2>&1\r\n'
                f'rd /s /q "{app_dir}"\r\n'
            )
            bat.write_text(script,encoding="ascii",errors="ignore")
            DETACHED=0x00000008; HIDDEN=0x08000000
            subprocess.Popen(["cmd","/c",str(bat)],creationflags=DETACHED|HIDDEN,
                             cwd=str(Path(tempfile.gettempdir())))
        else:
            desktop=Path.home()/".config/autostart/kestrel.desktop"
            try:
                if desktop.exists(): desktop.unlink()
            except Exception: pass
            QTimer.singleShot(1500,lambda: shutil.rmtree(app_dir,ignore_errors=True))

    class WeatherThread(QThread):
        ready=pyqtSignal(dict)
        def __init__(self, city=""):
            super().__init__(); self.city = city
        def run(self):
            try: self.ready.emit(get_weather(self.city) or {})
            except Exception: self.ready.emit({})

    def wait_until_stable(path, stable_time=4, max_wait=30):
        last_size = -1
        stable_start = None
        start = time.time()
        while time.time() - start < max_wait:
            if not os.path.exists(path): return False
            try: size = os.path.getsize(path)
            except OSError: return False
            if size == last_size:
                if stable_start is None: stable_start = time.time()
                elif time.time() - stable_start >= stable_time: return True
            else:
                last_size = size; stable_start = None
            time.sleep(1)
        return False

    class DownloadWatcher(QThread):
        new_file = pyqtSignal(str)
        def __init__(self):
            super().__init__(); self._stop = False
        def run(self):
            try:
                from watchdog.observers import Observer
                from watchdog.events import FileSystemEventHandler

                dl_path = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation)
                if not dl_path or not os.path.exists(dl_path):
                    dl_path = str(Path.home() / "Downloads")
                    if not os.path.exists(dl_path): dl_path = str(Path.home() / "Загрузки")

                _log(f"Watcher started on: {dl_path}")
                if not os.path.exists(dl_path): return

                class Handler(FileSystemEventHandler):
                    def __init__(self, cb): super().__init__(); self.cb = cb
                    def on_created(self, event):
                        if not event.is_directory:
                            if event.src_path.endswith(('.crdownload', '.part', '.tmp', '.opdownload')): return
                            threading.Thread(target=self._check, args=(event.src_path,), daemon=True).start()
                    def _check(self, path):
                        if wait_until_stable(path, stable_time=4):
                            self.cb(path)

                obs = Observer()
                obs.schedule(Handler(self.new_file.emit), dl_path, recursive=False)
                obs.start()
                while not self._stop: self.msleep(500)
                obs.stop(); obs.join()
            except Exception as e: _log(f"watcher critical error: {e}")
        def stop(self): self._stop = True

    class NotificationPopup(QWidget):
        def __init__(self, filepath, i18n):
            super().__init__()
            self.filepath = filepath
            self.i18n = i18n
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            self._build()
            self._position()
            QTimer.singleShot(15000, self.close)

        def _build(self):
            self.frame = QFrame(self)
            self.frame.setObjectName("notifFrame")
            self.frame.setStyleSheet(f"""
                QFrame#notifFrame {{
                    background: rgba(20, 25, 40, 240);
                    border: 1px solid rgba(255,255,255,40);
                    border-radius: 16px;
                }}
                QLabel {{ color: white; background: transparent; }}
                QPushButton {{
                    background: rgba(255,255,255,20);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 16px;
                    font-weight: bold;
                }}
                QPushButton#yes {{ background: #00d4aa; color: #0a0e1a; }}
                QPushButton#no {{ background: #ff4757; color: white; }}
            """)
            layout = QVBoxLayout(self.frame)
            layout.setContentsMargins(16, 16, 16, 16)
            layout.setSpacing(10)

            title = QLabel(f"🔔 {self.i18n('new_download')}")
            title.setStyleSheet("font-size: 14px; font-weight: bold;")
            layout.addWidget(title)

            name = QLabel(Path(self.filepath).name)
            name.setStyleSheet("font-size: 12px; color: #e0e5f0;")
            name.setWordWrap(True)
            layout.addWidget(name)

            q = QLabel(self.i18n('check_file'))
            q.setStyleSheet("font-size: 12px; color: #a8b2c8;")
            layout.addWidget(q)

            btns = QHBoxLayout()
            yes = QPushButton(self.i18n('yes'))
            yes.setObjectName("yes")
            yes.clicked.connect(self._on_yes)
            no = QPushButton(self.i18n('no'))
            no.setObjectName("no")
            no.clicked.connect(self.close)
            btns.addWidget(yes)
            btns.addWidget(no)
            layout.addLayout(btns)

            self.setFixedSize(300, 160)
            self.frame.setGeometry(0,0,self.width(), self.height())

        def _position(self):
            screen = QApplication.primaryScreen().availableGeometry()
            x = screen.right() - self.width() - 20
            y = screen.bottom() - self.height() - 20
            self.move(x, y)

        def _on_yes(self):
            for w in QApplication.topLevelWidgets():
                if isinstance(w, MainWindow):
                    w._show_window()
                    w._start([self.filepath])
                    break
            self.close()

    class Splash(QWidget):
        done_sig=pyqtSignal()
        def __init__(self):
            super().__init__()
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint|Qt.WindowType.WindowStaysOnTopHint|Qt.WindowType.SplashScreen)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            self.setFixedSize(420,300)
            self._pm = QPixmap(str(ICON)) if ICON.exists() else None
            frame=QFrame(self); frame.setObjectName("splashF"); frame.setGeometry(10,10,400,280)
            frame.setStyleSheet("QFrame#splashF{background:rgba(12,16,30,240);border:1px solid rgba(0,212,170,90);border-radius:22px;}")
            l=QVBoxLayout(frame); l.setContentsMargins(24,26,24,24); l.setSpacing(10)
            self.logo=QLabel(); self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter); self.logo.setMinimumHeight(96); l.addWidget(self.logo)
            t=QLabel("Kestrel"); t.setStyleSheet("font-size:32px;font-weight:800;color:#ffffff;")
            t.setAlignment(Qt.AlignmentFlag.AlignCenter); l.addWidget(t)
            s=QLabel("Антивирус нового поколения · "+CREDIT); s.setStyleSheet("font-size:12px;color:#8b93a8;")
            s.setAlignment(Qt.AlignmentFlag.AlignCenter); l.addWidget(s)
            self.bar=QProgressBar(); self.bar.setTextVisible(False); self.bar.setFixedHeight(6); self.bar.setRange(0,100)
            self.bar.setStyleSheet("QProgressBar{background:rgba(255,255,255,30);border:none;border-radius:3px;}QProgressBar::chunk{background:#00d4aa;border-radius:3px;}")
            l.addWidget(self.bar)
        def _paint_logo(self,scale):
            size=max(24,int(96*scale))
            if self._pm:
                self.logo.setPixmap(self._pm.scaled(size,size,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            else:
                self.logo.setText("🦅"); f=self.logo.font(); f.setPixelSize(size); self.logo.setFont(f)
        def start(self):
            self._paint_logo(0.6)
            self.setWindowOpacity(0.0); self.show(); self.raise_()
            fi=QPropertyAnimation(self,b"windowOpacity",self); fi.setDuration(350)
            fi.setStartValue(0.0); fi.setEndValue(1.0); fi.setEasingCurve(QEasingCurve.Type.OutCubic); fi.start()
            anim=QVariantAnimation(self); anim.setDuration(2100); anim.setStartValue(0); anim.setEndValue(100)
            def _step(v):
                self.bar.setValue(int(v))
                sc=0.7+0.35*abs(math.sin(math.pi*(float(v)/100)))
                self._paint_logo(sc)
            anim.valueChanged.connect(_step)
            anim.finished.connect(self._fade_out)
            anim.start()
        def _fade_out(self):
            out=QPropertyAnimation(self,b"windowOpacity",self); out.setDuration(400)
            out.setStartValue(1.0); out.setEndValue(0.0); out.setEasingCurve(QEasingCurve.Type.InCubic)
            out.finished.connect(self._close_emit)
            out.start()
        def _close_emit(self):
            self.close(); self.done_sig.emit()

    class DynamicIsland(QWidget):
        def __init__(self,cfg,i18n):
            super().__init__()
            self.cfg=cfg; self.i18n=i18n
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint|Qt.WindowType.WindowStaysOnTopHint|Qt.WindowType.Tool)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            self._expanded=False; self._status=self.i18n("ready")
            self._notif_active = False; self._game_mode = False
            self._outside = 0
            self._build(); self._set_size(False); self._reposition(); self._load_weather()
            self._wt=QTimer(self); self._wt.timeout.connect(self._load_weather); self._wt.start(15*60*1000)
            self._clock=QTimer(self); self._clock.timeout.connect(self._update_tick); self._clock.start(1000)
            self._stats_timer=QTimer(self); self._stats_timer.timeout.connect(self._update_stats); self._stats_timer.start(2000)

        def _build(self):
            self.accent=self.cfg.get("accent")
            opacity=self.cfg.get("island","opacity",default=85)
            cr=max(10,int(self.cfg.get("corner_radius",default=12)))
            self.frame=QFrame(self); self.frame.setObjectName("isF")
            self.frame.setStyleSheet(f"""
                QFrame#isF{{background:rgba(15,20,35,{opacity});border:1px solid {self.accent}60;border-radius:{cr}px;}}
                QLabel{{color:#ffffff;background:transparent;}}
                QLabel#isT{{font-weight:600;font-size:13px;}}
                QLabel#isS{{color:#e0e5f0;font-size:11px;font-weight:600;}}
                QPushButton{{background:rgba(255,255,255,15);color:#f0f4ff;border:none;border-radius:8px;padding:4px 8px;font-size:11px;font-weight:600;}}
                QPushButton:hover{{background:rgba(255,255,255,30);}}
                QPushButton#big{{background:rgba(255,255,255,20);padding:8px 12px;font-size:12px;border-radius:{cr}px;}}
                QPushButton#big:hover{{background:{self.accent}60;}}
                QPushButton#toggle{{background:rgba(255,255,255,15);padding:8px 12px;border-radius:{cr}px;font-size:12px;}}
                QPushButton#toggle:checked{{background:{self.accent};color:#0a0e1a;}}
                QFrame#div{{background:rgba(255,255,255,20);max-height:1px;}}
                QLabel#appBtn{{background:rgba(255,255,255,15);border-radius:{cr}px;padding:8px;font-size:11px;font-weight:600;}}
                QLabel#appBtn:hover{{background:{self.accent}60;}}
            """)
            self.frame.setLayout(QVBoxLayout())
            self.frame.layout().setContentsMargins(0,0,0,0); self.frame.layout().setSpacing(0)
            self._build_collapsed(); self._build_expanded(); self._show_collapsed()

        def _build_collapsed(self):
            self.collapsed=QWidget()
            l=QHBoxLayout(self.collapsed); l.setContentsMargins(14,8,14,8); l.setSpacing(8)
            self.logo=QLabel()
            if ICON.exists():
                self.logo.setPixmap(QPixmap(str(ICON)).scaled(24,24,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            l.addWidget(self.logo)
            self.c_lbl=QLabel(self._status); self.c_lbl.setObjectName("isT")
            l.addWidget(self.c_lbl); l.addStretch()
            self.c_notif=QLabel(""); self.c_notif.setStyleSheet(f"color:{self.accent};font-weight:700;")
            self.c_notif.setVisible(False); l.addWidget(self.c_notif)
            self.c_stats=QLabel(""); self.c_stats.setObjectName("isS")
            if self.cfg.get("island","show_stats",default=True): l.addWidget(self.c_stats)
            self.c_weather=QLabel("🌡️"); self.c_weather.setStyleSheet("font-size:13px;")
            if self.cfg.get("island","show_weather",default=True): l.addWidget(self.c_weather)
            self.frame.layout().addWidget(self.collapsed)

        def _build_expanded(self):
            self.expanded=QWidget()
            l=QVBoxLayout(self.expanded); l.setContentsMargins(16,14,16,14); l.setSpacing(10)
            h=QHBoxLayout()
            ic=QLabel()
            if ICON.exists():
                ic.setPixmap(QPixmap(str(ICON)).scaled(24,24,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            h.addWidget(ic); title=QLabel("Kestrel"); title.setStyleSheet("font-size:14px;font-weight:700;")
            h.addWidget(title); h.addStretch()
            self.e_status=QLabel(self._status); self.e_status.setObjectName("isS")
            h.addWidget(self.e_status)
            close=QPushButton("✕"); close.setFixedSize(24,24); close.clicked.connect(self._collapse); h.addWidget(close)
            l.addLayout(h)

            dash=QHBoxLayout()
            self.w_box=QWidget(); wl=QVBoxLayout(self.w_box); wl.setContentsMargins(0,0,0,0)
            self.w_icon=QLabel("🌡️"); self.w_icon.setStyleSheet("font-size:24px;"); wl.addWidget(self.w_icon)
            self.w_temp=QLabel("—"); self.w_temp.setStyleSheet("font-size:16px;font-weight:700;"); wl.addWidget(self.w_temp)
            dash.addWidget(self.w_box)
            self.s_box=QWidget(); sl=QVBoxLayout(self.s_box); sl.setContentsMargins(0,0,0,0)
            self.s_cpu=QLabel("CPU: —"); self.s_cpu.setObjectName("isS"); sl.addWidget(self.s_cpu)
            self.s_ram=QLabel("RAM: —"); self.s_ram.setObjectName("isS"); sl.addWidget(self.s_ram)
            dash.addWidget(self.s_box); l.addLayout(dash)

            d2=QFrame(); d2.setObjectName("div"); l.addWidget(d2)
            self.notif_area=QLabel(self.i18n("no_notifications")); self.notif_area.setObjectName("isS")
            self.notif_area.setWordWrap(True); l.addWidget(self.notif_area)

            self.action_btns=QWidget(); self.action_btns.setVisible(False)
            al=QHBoxLayout(self.action_btns); al.setContentsMargins(0,0,0,0); al.setSpacing(6)
            self.btn_yes=QPushButton(self.i18n("yes")); self.btn_yes.setObjectName("primary")
            self.btn_no=QPushButton(self.i18n("no")); self.btn_no.setObjectName("danger")
            al.addWidget(self.btn_yes); al.addWidget(self.btn_no)
            l.addWidget(self.action_btns)

            g_frame = QFrame(); g_frame.setStyleSheet("background:rgba(255,255,255,10);border-radius:10px;")
            gl = QVBoxLayout(g_frame); gl.setContentsMargins(10,10,10,10)
            gl.addWidget(QLabel("<b>🎮 " + self.i18n("tab_graphics") + "</b>"))
            
            game_row = QHBoxLayout()
            self.game_combo = QComboBox(); self.game_combo.setStyleSheet("background:rgba(0,0,0,100);color:white;border:1px solid rgba(255,255,255,30);")
            self._load_games_to_combo()
            game_row.addWidget(self.game_combo, 1)
            btn_add_game = QPushButton("+"); btn_add_game.setFixedSize(24, 24)
            btn_add_game.setToolTip("Добавить игру")
            btn_add_game.clicked.connect(self._quick_add_game)
            game_row.addWidget(btn_add_game)
            gl.addLayout(game_row)

            gh = QHBoxLayout()
            self.preset_combo = QComboBox()
            self.preset_combo.addItem(self.i18n("preset_none"), "none")
            self.preset_combo.addItem(self.i18n("preset_low"), "low")
            self.preset_combo.addItem(self.i18n("preset_med"), "med")
            self.preset_combo.addItem(self.i18n("preset_high"), "high")
            self.preset_combo.addItem(self.i18n("preset_ultra"), "ultra")
            self.preset_combo.setStyleSheet("background:rgba(0,0,0,100);color:white;border:1px solid rgba(255,255,255,30);")
            gh.addWidget(self.preset_combo)
            btn_launch = QPushButton("🚀 " + self.i18n("graph_launch")); btn_launch.setObjectName("big")
            btn_launch.clicked.connect(self._launch_game_from_island)
            gh.addWidget(btn_launch); gl.addLayout(gh); l.addWidget(g_frame)

            ah=QHBoxLayout()
            self.accel_btn=QPushButton("🚀 Boost FPS")
            self.accel_btn.setObjectName("toggle")
            self.accel_btn.setCheckable(True); self.accel_btn.setChecked(self.cfg.get("accelerator","enabled",default=False))
            self._update_accel_btn(); self.accel_btn.toggled.connect(self._toggle_boost_fps)
            ah.addWidget(QLabel("⚡ "+self.i18n("quick_actions"))); ah.addStretch(); ah.addWidget(self.accel_btn)
            l.addLayout(ah)

            self.apps_grid=QGridLayout(); self.apps_grid.setSpacing(6); l.addLayout(self.apps_grid)
            l.addStretch()

            bh=QHBoxLayout(); bh.setSpacing(6)
            self.btn_scan=QPushButton("📄"); self.btn_scan.setObjectName("big"); self.btn_scan.clicked.connect(self._go_scan)
            self.btn_set=QPushButton("⚙"); self.btn_set.setObjectName("big"); self.btn_set.clicked.connect(self._go_settings)
            self.btn_boost=QPushButton("⚡"); self.btn_boost.setObjectName("big"); self.btn_boost.clicked.connect(self._boost_now)
            bh.addWidget(self.btn_scan,2); bh.addWidget(self.btn_set,2); bh.addWidget(self.btn_boost,1)
            l.addLayout(bh)
            self.expanded.setVisible(False)
            self.frame.layout().addWidget(self.expanded)
            self._rebuild_apps()

        def _quick_add_game(self):
            p, _ = QFileDialog.getOpenFileName(None, "Выбрать игру", filter="Executable (*.exe)")
            if not p: return
            name = Path(p).stem
            profiles = self.cfg.get("graphics_profiles", default=[]) or []
            profiles.append({"name": name, "path": p, "preset": "none", "rtx": False, "dlss": False, "args": ""})
            self.cfg.set("graphics_profiles", value=profiles)
            self.cfg.save()
            self._load_games_to_combo()
            self.notify("Добавлено", f"Игра {name} добавлена")

        def _load_games_to_combo(self):
            current = self.game_combo.currentText()
            self.game_combo.clear()
            games = self.cfg.get("graphics_profiles", default=[]) or []
            if not games:
                self.game_combo.addItem("Нет игр", "")
            else:
                for g in games: self.game_combo.addItem(g["name"], g["path"])
                idx = self.game_combo.findText(current)
                if idx >= 0: self.game_combo.setCurrentIndex(idx)

        def _launch_game_from_island(self):
            path = self.game_combo.currentData()
            if not path: return
            preset = self.preset_combo.currentData()
            rtx, dlss, args = False, False, ""
            for g in self.cfg.get("graphics_profiles", default=[]):
                if g["path"] == path:
                    rtx = g.get("rtx", False); dlss = g.get("dlss", False); args = g.get("args", "")
                    break
            launch_game_with_settings(path, preset, rtx, dlss, args)
            self.notify(self.i18n("game_running"), f"{Path(path).stem} ({preset})")
            self._collapse()

        def _mouse_in(self):
            try: return self.geometry().contains(QCursor.pos())
            except Exception: return True

        def _check_outside(self):
            if not self._expanded or self._notif_active: return
            if QApplication.activePopupWidget(): self._outside=0; return
            if self._mouse_in(): self._outside=0; return
            self._outside+=1
            if self._outside>=2: self._collapse(); self._outside=0

        def _update_tick(self):
            self._check_outside()
            if self._notif_active: return
            self.c_notif.setText(datetime.now().strftime("%H:%M"))
            self.c_notif.setVisible(True)

        def _update_stats(self):
            if not self.cfg.get("island","show_stats",default=True): return
            st = get_pc_stats()
            self.c_stats.setText(f"CPU {st['cpu']}% | RAM {st['ram']}%")
            self.s_cpu.setText(f"CPU: {st['cpu']}%")
            self.s_ram.setText(f"RAM: {st['ram']}%")

        def notify(self, title, msg):
            self._notif_active = True; self.c_notif.setText(f"🔔 {title}")
            self.c_notif.setStyleSheet(f"color:{self.accent};font-weight:700;"); self.c_notif.setVisible(True)
            self.notif_area.setText(f"<b>{title}</b><br>{msg}"); self.notif_area.setStyleSheet("color:#fff;")
            self.action_btns.setVisible(False)
            self._expand(); QTimer.singleShot(8000, self._reset_notif)

        def _reset_notif(self):
            self._notif_active = False
            self.c_notif.setStyleSheet(f"color:#fff;font-weight:600;")
            self.notif_area.setText(self.i18n("no_notifications"))
            self.notif_area.setStyleSheet("color:#e0e5f0;")
            self.action_btns.setVisible(False)
            self._status = self.i18n("ready")
            self.c_lbl.setText(self._status)
            self.e_status.setText(self._status)

        def _update_accel_btn(self):
            on = self.accel_btn.isChecked()
            self.accel_btn.setText("🚀 Boost FPS: ВКЛ" if on else "🚀 Boost FPS: ВЫКЛ")

        def _toggle_boost_fps(self, checked):
            self.cfg.set("accelerator", "enabled", value=checked)
            self.cfg.save()
            self._update_accel_btn()
            if checked:
                self._boost_now()

        def _boost_now(self):
            n = free_ram()
            k = kill_bloat(self.cfg.get("accelerator", "bloat_processes"))
            self.notify("⚡ Boost FPS", f"RAM очищена ({n} проц.), закрыто {len(k)} фоновых задач.")

        def _rebuild_apps(self):
            while self.apps_grid.count():
                it=self.apps_grid.takeAt(0)
                if it.widget(): it.widget().deleteLater()
            apps=self.cfg.get("island","apps",default=[]) or []
            for i,app in enumerate(apps[:8]):
                btn=self._make_app_btn(app); self.apps_grid.addWidget(btn,i//4,i%4)
            if not apps:
                add_btn = QPushButton("+")
                add_btn.setObjectName("appBtn")
                add_btn.setFixedHeight(38)
                add_btn.clicked.connect(self._add_app)
                self.apps_grid.addWidget(add_btn, 0, 0)

        def _add_app(self):
            p, _ = QFileDialog.getOpenFileName(None, self.i18n("island_add_app"), filter="Executables (*.exe *.bat *.cmd)")
            if not p: return
            name = Path(p).stem[:12]
            apps = self.cfg.get("island", "apps", default=[]) or []
            apps.append({"name": name, "path": p})
            self.cfg.set("island", "apps", value=apps)
            self.cfg.save()
            self._rebuild_apps()

        def _make_app_btn(self,app):
            name=app.get("name","App"); path=app.get("path","")
            btn=QPushButton(); btn.setObjectName("appBtn"); btn.setToolTip(name)
            try:
                prov=QFileIconProvider(); ic=prov.icon(QFileInfo(path))
                if not ic.isNull(): btn.setIcon(ic); btn.setIconSize(QSize(20,20))
            except Exception: pass
            btn.setText(name[:8]); btn.setFixedHeight(38)
            btn.clicked.connect(lambda: self._run_app(path))
            btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            btn.customContextMenuRequested.connect(lambda pos,b=btn,a=app: self._app_ctx(b,a))
            return btn

        def _app_ctx(self,btn,app):
            m=QMenu(btn); rm=m.addAction(self.i18n("remove"))
            if m.exec(btn.mapToGlobal(btn.rect().bottomLeft()))==rm:
                apps=[a for a in self.cfg.get("island","apps",default=[]) if a!=app]
                self.cfg.set("island","apps",value=apps); self.cfg.save(); self._rebuild_apps()

        def _run_app(self,path):
            try:
                if self.cfg.get("accelerator","enabled",default=False):
                    if self.cfg.get("accelerator","free_ram_on_boost",default=True): free_ram()
                    if self.cfg.get("accelerator","kill_bloat",default=False): kill_bloat(self.cfg.get("accelerator","bloat_processes"))
                if sys.platform=="win32": os.startfile(path)
                elif sys.platform=="darwin": subprocess.Popen(["open",path])
                else: subprocess.Popen([path])
                self.notify("Запуск", f"Открыто: {Path(path).name}")
            except Exception as e: QMessageBox.warning(self,"Launch",str(e))

        def _load_weather(self):
            self._wth=WeatherThread(self.cfg.get("city","")); self._wth.ready.connect(self._weather_done); self._wth.start()

        def _weather_done(self,data):
            if not data:
                self.c_weather.setText("🌡️ —")
                self.w_temp.setText("—")
                return
            desc = data.get('desc', '')
            self.c_weather.setText(f"{data['icon']} {data['temp']} {desc}")
            self.c_weather.setToolTip(f"{data['desc']}, влажн. {data['humidity']}, ветер {data['wind']}")
            self.w_icon.setText(data["icon"])
            self.w_temp.setText(data["temp"])
            self._set_size(self._expanded)

        def _show_collapsed(self): self.collapsed.setVisible(True); self.expanded.setVisible(False)
        def _show_expanded(self): self.collapsed.setVisible(False); self.expanded.setVisible(True)
        def _set_size(self,expanded):
            self._expanded=expanded
            if expanded:
                w = self.cfg.get("island", "w_expanded", default=400)
                h = self.cfg.get("island", "h_expanded", default=500)
                self.setFixedSize(w, h)
            else:
                h = self.cfg.get("island", "h_collapsed", default=48)
                if self.cfg.get("island", "auto_width", default=True):
                    self.collapsed.adjustSize()
                    self.frame.layout().activate()
                    w = self.collapsed.sizeHint().width()
                    self.setFixedSize(w, h)
                else:
                    w = self.cfg.get("island", "w_collapsed", default=320)
                    self.setFixedSize(w, h)
            self.frame.setGeometry(0,0,self.width(),self.height())

        def _expand(self):
            self._load_games_to_combo()
            self._show_expanded(); self._set_size(True); self._reposition()
            self._outside=0
            self.cfg.set("island","expanded",value=True); self.cfg.save(); self.setFocus()
        def _collapse(self):
            self._show_collapsed(); self._set_size(False); self._reposition()
            self._outside=0
            self.cfg.set("island","expanded",value=False); self.cfg.save()
        def _reposition(self):
            scr=QApplication.primaryScreen().availableGeometry()
            pos=self.cfg.get("island","position",default="top-center")
            if pos=="top-center": x=scr.center().x()-self.width()//2; y=scr.top()+16
            elif pos=="bottom": x=scr.center().x()-self.width()//2; y=scr.bottom()-self.height()-16
            else: x,y=80,80
            self.move(x,y)
        def update_status(self,text,progress=None):
            self._status=text
            if progress is not None: self.c_lbl.setText(f"{text} {progress}%")
            else: self.c_lbl.setText(text)
            self.e_status.setText(text)
        def mousePressEvent(self,e):
            if e.button()==Qt.MouseButton.LeftButton and not self._expanded: self._expand()
        def focusOutEvent(self,e):
            if self._expanded:
                def _maybe_collapse():
                    if not self._expanded: return
                    fw=QApplication.focusWidget()
                    if fw and self.isAncestorOf(fw): return
                    if QApplication.activePopupWidget(): return
                    if self._mouse_in(): return
                    self._collapse()
                QTimer.singleShot(250,_maybe_collapse)
            super().focusOutEvent(e)
        def _go_scan(self):
            for w in QApplication.topLevelWidgets():
                if isinstance(w,MainWindow): w._scan_file(); return
        def _go_settings(self):
            for w in QApplication.topLevelWidgets():
                if isinstance(w,MainWindow): w._show_window(); w._open_settings(); return

    class ScanWorker(QThread):
        progress=pyqtSignal(int,int,str)
        result=pyqtSignal(dict)
        done=pyqtSignal(bool,str)
        def __init__(self,targets,cfg,i18n):
            super().__init__()
            self.targets=targets; self.cfg=cfg; self.i18n=i18n; self._stop=False
        def stop(self):
            self._stop=True
        def run(self):
            try:
                files=self._collect()
                if not files:
                    self.done.emit(False,self.i18n("error")); return
                total=len(files)
                use_vt=self.cfg.get("features","virustotal") and self.cfg.get("api_key")
                use_h=self.cfg.get("features","heuristics")
                mx=self.cfg.get("scan","max_size_mb",default=50)*1024*1024
                for i,fp in enumerate(files,1):
                    if self._stop: self.done.emit(False,"stopped"); return
                    self.progress.emit(i,total,fp.name)
                    try:
                        if fp.stat().st_size>mx: continue
                        sha=sha256_of(fp)
                        h=analyze_heuristics(fp) if use_h else None
                        v=vt_lookup(self.cfg.get("api_key"),sha) if use_vt else None
                        verdict="CLEAN"
                        if (h and h.verdict=="MALICIOUS") or (v and v.get("found") and v.get("malicious",0)>0): verdict="MALICIOUS"
                        elif (h and h.verdict=="SUSPICIOUS") or (v and v.get("found") and v.get("suspicious",0)>0): verdict="SUSPICIOUS"
                        self.result.emit({"path":str(fp),"name":fp.name,"sha256":sha,"verdict":verdict,"heuristics":h,"vt":v})
                    except Exception as e:
                        self.result.emit({"path":str(fp),"name":fp.name,"verdict":"ERROR","error":str(e)})
                self.done.emit(True,f"{self.i18n('scan_done')}. {total}")
            except Exception as e: self.done.emit(False,str(e))
        def _collect(self):
            files=[]; rec=self.cfg.get("scan","recursive",default=True)
            skip=set(self.cfg.get("scan","skip_exts",default=[]))
            for t in self.targets:
                p=Path(t)
                if p.is_file(): files.append(p)
                elif p.is_dir():
                    for f in p.glob("**/*" if rec else "*"):
                        if f.is_file() and f.suffix.lower() not in skip: files.append(f)
            return files

    class FirstRun(QDialog):
        def __init__(self,cfg):
            super().__init__()
            self.cfg=cfg; self.i18n=I18n(cfg.get("language"))
            self.setWindowTitle("Kestrel Setup"); self.setFixedSize(560,580)
            self.setStyleSheet(qss(cfg.get("theme"),cfg.get("accent"),cfg.get("corner_radius",default=12)))
            if ICON.exists(): self.setWindowIcon(QIcon(str(ICON)))
            l=QVBoxLayout(self); l.setContentsMargins(40,40,40,40); l.setSpacing(12)
            if ICON.exists():
                img=QLabel(); img.setPixmap(QPixmap(str(ICON)).scaled(80,80,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
                img.setAlignment(Qt.AlignmentFlag.AlignCenter); l.addWidget(img)
            t=QLabel(self.i18n("welcome_title")); t.setObjectName("title"); t.setAlignment(Qt.AlignmentFlag.AlignCenter); l.addWidget(t)
            st=QLabel(self.i18n("tagline")); st.setObjectName("sub"); st.setAlignment(Qt.AlignmentFlag.AlignCenter); l.addWidget(st)
            l.addWidget(self._mk(self.i18n("language")))
            self.lang=QComboBox(); self.lang.addItem("🇷🇺 Русский","ru"); self.lang.addItem("🇬🇧 English","en")
            self.lang.setCurrentIndex(0 if self.i18n.lang=="ru" else 1); self.lang.currentIndexChanged.connect(self._chg); l.addWidget(self.lang)
            l.addWidget(self._mk(self.i18n("city_label")))
            self.city=QLineEdit(self.cfg.get("city","")); self.city.setPlaceholderText(self.i18n("city_hint")); l.addWidget(self.city)
            l.addWidget(self._mk(self.i18n("api_key_label")))
            self.api=QLineEdit(); self.api.setEchoMode(QLineEdit.EchoMode.Password); l.addWidget(self.api)
            l.addStretch()
            r=QHBoxLayout()
            sk=QPushButton(self.i18n("skip")); sk.clicked.connect(self._skip)
            nx=QPushButton(self.i18n("finish")); nx.setObjectName("primary"); nx.clicked.connect(self._fin)
            r.addWidget(sk); r.addStretch(); r.addWidget(nx); l.addLayout(r)
        def _mk(self,t): l=QLabel(t); l.setObjectName("cardT"); return l
        def _chg(self):
            lang=self.lang.currentData(); self.cfg.set("language",value=lang); self.i18n.set_lang(lang)
        def _skip(self): self.cfg.set("first_run",value=False); self.cfg.save(); self.accept()
        def _fin(self):
            self.cfg.set("api_key",value=self.api.text().strip())
            self.cfg.set("city",value=self.city.text().strip())
            self.cfg.set("first_run",value=False); self.cfg.save(); self.accept()

    class AccelWidget(QWidget):
        def __init__(self,cfg,i18n):
            super().__init__(); self.cfg=cfg; self.i18n=i18n
            l=QVBoxLayout(self); l.setContentsMargins(20,20,20,20); l.setSpacing(12)
            bf=QFrame(); bf.setObjectName("card"); bl=QVBoxLayout(bf)
            t=QLabel("🎮 "+i18n("accel_boost")); t.setObjectName("cardT"); bl.addWidget(t)
            self.pl=QListWidget(); self.pl.setMaximumHeight(140); bl.addWidget(self.pl)
            r=QHBoxLayout()
            rf=QPushButton("🔄"); rf.clicked.connect(self._refresh)
            bs=QPushButton("⚡ "+i18n("accel_boost")); bs.setObjectName("primary"); bs.clicked.connect(self._boost)
            fr=QPushButton("🧹 "+i18n("accel_free_ram")); fr.clicked.connect(self._free)
            kb=QPushButton("✕ "+i18n("accel_kill_bloat")); kb.setObjectName("danger"); kb.clicked.connect(self._kill)
            for b in (rf,bs,fr,kb): r.addWidget(b)
            bl.addLayout(r); l.addWidget(bf)
            sf=QFrame(); sf.setObjectName("card"); sl=QVBoxLayout(sf)
            st=QLabel("🎨 "+i18n("accel_shaders")); st.setObjectName("cardT"); sl.addWidget(st)
            self.sl=QListWidget(); self.sl.setMaximumHeight(120); sl.addWidget(self.sl)
            r2=QHBoxLayout()
            de=QPushButton("🔍 "+i18n("accel_detect")); de.clicked.connect(self._detect)
            cl=QPushButton("🗑 "+i18n("accel_clear")); cl.setObjectName("danger"); cl.clicked.connect(self._clear)
            r2.addWidget(de); r2.addWidget(cl); r2.addStretch(); sl.addLayout(r2)
            l.addWidget(sf); l.addStretch(); self._refresh(); self._detect()
        def _refresh(self):
            self.pl.clear()
            for p in list_processes()[:20]:
                it=QListWidgetItem(f"{p['name']} ({p['mem_mb']} MB)"); it.setData(Qt.ItemDataRole.UserRole,p["pid"]); self.pl.addItem(it)
        def _boost(self):
            it=self.pl.currentItem()
            if it:
                boost_process(it.data(Qt.ItemDataRole.UserRole),self.cfg.get("accelerator","boost_priority",default="high"))
                if self.cfg.get("accelerator","free_ram_on_boost",default=True): free_ram()
        def _free(self): QMessageBox.information(self,self.i18n("ok"),f"Trimmed {free_ram()} procs")
        def _kill(self): QMessageBox.information(self,self.i18n("ok"),", ".join(kill_bloat(self.cfg.get("accelerator","bloat_processes"))))
        def _detect(self):
            self.sl.clear()
            for p in detect_shader_paths():
                it=QListWidgetItem(f"{p['label']} — {p['size_mb']} MB\n{p['path']}"); it.setData(Qt.ItemDataRole.UserRole,p["path"]); self.sl.addItem(it)
        def _clear(self):
            it=self.sl.currentItem()
            if not it: return
            if QMessageBox.question(self,self.i18n("accel_clear"),it.data(Qt.ItemDataRole.UserRole))==QMessageBox.StandardButton.Yes:
                clear_folder(it.data(Qt.ItemDataRole.UserRole)); self._detect()

    class GraphicsWidget(QWidget):
        def __init__(self,cfg,i18n):
            super().__init__(); self.cfg=cfg; self.i18n=i18n
            l=QVBoxLayout(self); l.setContentsMargins(20,20,20,20); l.setSpacing(12)
            l.addWidget(QLabel("<h2>Настройки графики</h2>"))
            self.gl=QListWidget(); l.addWidget(self.gl)
            f=QFrame(); f.setObjectName("card"); fl=QVBoxLayout(f)
            r1=QHBoxLayout()
            self.g_name=QLineEdit(); self.g_name.setPlaceholderText(self.i18n("graph_name"))
            self.g_path=QLineEdit(); self.g_path.setPlaceholderText(self.i18n("graph_path"))
            btn_browse=QPushButton("📁"); btn_browse.clicked.connect(self._browse)
            r1.addWidget(self.g_name,1); r1.addWidget(self.g_path,2); r1.addWidget(btn_browse)
            fl.addLayout(r1)
            r2=QHBoxLayout()
            fl.addWidget(QLabel(self.i18n("graph_preset")))
            self.g_preset=QComboBox()
            for t,v in [("Нету","none"),("Низкие","low"),("Средние","med"),("Высокие","high"),("Ультра","ultra")]:
                self.g_preset.addItem(t,v)
            r2.addWidget(self.g_preset)
            self.g_rtx=QCheckBox(self.i18n("graph_rtx")); self.g_rtx.setToolTip(self.i18n("graph_rtx_desc"))
            self.g_dlss=QCheckBox(self.i18n("graph_dlss")); self.g_dlss.setToolTip(self.i18n("graph_dlss_desc"))
            r2.addWidget(self.g_rtx); r2.addWidget(self.g_dlss); r2.addStretch()
            fl.addLayout(r2)
            r3=QHBoxLayout()
            self.g_args=QLineEdit(); self.g_args.setPlaceholderText(self.i18n("graph_args"))
            btn_add=QPushButton("+ "+self.i18n("graph_add")); btn_add.setObjectName("primary"); btn_add.clicked.connect(self._add)
            r3.addWidget(self.g_args,2); r3.addWidget(btn_add)
            fl.addLayout(r3); l.addWidget(f)
            self.profiles = self.cfg.get("graphics_profiles", default=[]) or []; self._update_list()
        def _browse(self):
            p,_=QFileDialog.getOpenFileName(self,"Exe")
            if p: self.g_path.setText(p)
        def _update_list(self):
            self.gl.clear()
            for prof in self.profiles:
                rtx="[RTX]" if prof.get("rtx") else ""; dlss="[DLSS]" if prof.get("dlss") else ""
                pr=f"[{prof.get('preset','none')}]"
                it=QListWidgetItem(f"{prof['name']} {pr} {rtx}{dlss}"); it.setData(Qt.ItemDataRole.UserRole,prof); self.gl.addItem(it)
            self.gl.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu); self.gl.customContextMenuRequested.connect(self._ctx)
        def _ctx(self,pos):
            it=self.gl.itemAt(pos)
            if not it: return
            m=QMenu(self); run=m.addAction(self.i18n("graph_launch")); rm=m.addAction(self.i18n("remove"))
            act=m.exec(self.gl.mapToGlobal(pos))
            if act==run:
                prof=it.data(Qt.ItemDataRole.UserRole)
                launch_game_with_settings(prof["path"],prof.get("preset","none"),prof.get("rtx",False),prof.get("dlss",False),prof.get("args",""))
            elif act==rm:
                self.profiles.remove(it.data(Qt.ItemDataRole.UserRole)); self.cfg.set("graphics_profiles", value=self.profiles); self.cfg.save(); self._update_list()
        def _add(self):
            name=self.g_name.text().strip(); path=self.g_path.text().strip()
            if not name or not path: return
            self.profiles.append({
                "name":name, "path":path, "preset":self.g_preset.currentData(),
                "rtx":self.g_rtx.isChecked(), "dlss":self.g_dlss.isChecked(), "args":self.g_args.text().strip()
            })
            self.cfg.set("graphics_profiles", value=self.profiles); self.cfg.save(); self._update_list()
            self.g_name.clear(); self.g_path.clear(); self.g_args.clear()

    PRESET_COLORS=["#00d4aa","#0088ff","#7c4dff","#ff4757","#ffb020","#ff6ec7","#00e5ff","#4caf50"]

    class Settings(QDialog):
        def __init__(self,cfg,main=None):
            super().__init__()
            self.cfg=cfg; self.main=main; self.i18n=I18n(cfg.get("language"))
            self.setWindowTitle(self.i18n("settings_title")); self.resize(700,680)
            self.setStyleSheet(qss(cfg.get("theme"),cfg.get("accent"),cfg.get("corner_radius",default=12)))
            if ICON.exists(): self.setWindowIcon(QIcon(str(ICON)))
            self._accent=cfg.get("accent")
            l=QVBoxLayout(self); l.setContentsMargins(20,20,20,20)
            t=QTabWidget()
            t.addTab(self._general(),self.i18n("tab_general"))
            t.addTab(self._island(),self.i18n("tab_island"))
            t.addTab(self._vt(),self.i18n("tab_vt"))
            t.addTab(self._accel(),self.i18n("tab_accel"))
            t.addTab(self._updates(),self.i18n("tab_updates"))
            l.addWidget(t)
            r=QHBoxLayout(); r.addStretch()
            self.un_btn=QPushButton(self.i18n("uninstall")); self.un_btn.setObjectName("danger")
            self.un_btn.clicked.connect(self._uninstall)
            r.addWidget(self.un_btn)
            c=QPushButton(self.i18n("cancel")); c.clicked.connect(self.reject)
            s=QPushButton(self.i18n("save")); s.setObjectName("primary"); s.clicked.connect(self._save)
            r.addWidget(c); r.addWidget(s); l.addLayout(r)
        def _l(self,t): l=QLabel(t); l.setObjectName("cardT"); return l
        def _general(self):
            w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(20,20,20,20); l.setSpacing(12)
            l.addWidget(self._l(self.i18n("language")))
            self.lang=QComboBox(); self.lang.addItem("🇷🇺 Русский","ru"); self.lang.addItem("🇬🇧 English","en")
            self.lang.setCurrentIndex(0 if self.i18n.lang=="ru" else 1); l.addWidget(self.lang)
            l.addWidget(self._l(self.i18n("theme")))
            self.theme=QComboBox()
            for k,key in [("dark","theme_dark"),("light","theme_light"),("glass","theme_glass")]: self.theme.addItem(self.i18n(key),k)
            self.theme.setCurrentIndex({"dark":0,"light":1,"glass":2}.get(self.cfg.get("theme"),0)); l.addWidget(self.theme)
            l.addWidget(self._l(self.i18n("accent")))
            acc_row=QHBoxLayout(); acc_row.setSpacing(8)
            self._accent_btns=[]
            for c in PRESET_COLORS:
                b=QPushButton(); b.setFixedSize(34,34); b.setToolTip(c)
                b.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                self._style_swatch(b,c)
                b.clicked.connect(lambda _,col=c: self._set_accent(col))
                acc_row.addWidget(b); self._accent_btns.append(b)
            custom=QPushButton("🎨 "+self.i18n("custom_color")); custom.clicked.connect(self._pick_accent)
            acc_row.addWidget(custom); acc_row.addStretch()
            l.addLayout(acc_row)
            l.addWidget(self._l(self.i18n("corner_radius")))
            cr_row=QHBoxLayout()
            self.cr=QSlider(Qt.Orientation.Horizontal); self.cr.setRange(0,30); self.cr.setValue(int(self.cfg.get("corner_radius",default=12)))
            self.cr_val=QLabel(f"{self.cr.value()} px"); self.cr_val.setMinimumWidth(50)
            self.cr.valueChanged.connect(lambda v: self.cr_val.setText(f"{v} px"))
            cr_row.addWidget(self.cr,1); cr_row.addWidget(self.cr_val)
            l.addLayout(cr_row)
            self.as_=QCheckBox(self.i18n("autostart")); self.as_.setChecked(is_autostart()); l.addWidget(self.as_)
            l.addStretch(); return w
        def _style_swatch(self,btn,color):
            btn.setStyleSheet(f"QPushButton{{background:{color};border:2px solid transparent;border-radius:8px;min-width:34px;padding:0;}}"
                              f"QPushButton:hover{{border-color:#ffffff;}}"
                              f"QPushButton:checked{{border-color:#ffffff;}}")
            btn.setCheckable(True); btn.setChecked(color.lower()==str(self._accent).lower())
        def _set_accent(self,color):
            self._accent=color
            for b in self._accent_btns:
                b.setChecked(b.toolTip().lower()==color.lower())
        def _pick_accent(self):
            col=QColorDialog.getColor(QColor(self._accent),self,self.i18n("pick_color"))
            if col.isValid(): self._set_accent(col.name())
        def _island(self):
            w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(20,20,20,20); l.setSpacing(12)
            self.isw=QCheckBox(self.i18n("island_show_weather")); self.isw.setChecked(self.cfg.get("island","show_weather",default=True)); l.addWidget(self.isw)
            self.iss=QCheckBox(self.i18n("island_show_stats")); self.iss.setChecked(self.cfg.get("island","show_stats",default=True)); l.addWidget(self.iss)
            l.addWidget(self._l(self.i18n("island_opacity")))
            self.iop=QSlider(Qt.Orientation.Horizontal); self.iop.setRange(30,100); self.iop.setValue(int(self.cfg.get("island","opacity",default=85))); l.addWidget(self.iop)
            
            l.addWidget(self._l(self.i18n("island_size")))
            sz_l = QGridLayout()
            sz_l.addWidget(QLabel(self.i18n("island_w_c")), 0, 0)
            self.w_c = QSpinBox(); self.w_c.setRange(150, 1000); self.w_c.setValue(self.cfg.get("island", "w_collapsed", default=320))
            sz_l.addWidget(self.w_c, 0, 1)
            sz_l.addWidget(QLabel(self.i18n("island_h_c")), 1, 0)
            self.h_c = QSpinBox(); self.h_c.setRange(24, 200); self.h_c.setValue(self.cfg.get("island", "h_collapsed", default=48))
            sz_l.addWidget(self.h_c, 1, 1)
            sz_l.addWidget(QLabel(self.i18n("island_w_e")), 2, 0)
            self.w_e = QSpinBox(); self.w_e.setRange(200, 1500); self.w_e.setValue(self.cfg.get("island", "w_expanded", default=400))
            sz_l.addWidget(self.w_e, 2, 1)
            sz_l.addWidget(QLabel(self.i18n("island_h_e")), 3, 0)
            self.h_e = QSpinBox(); self.h_e.setRange(200, 1500); self.h_e.setValue(self.cfg.get("island", "h_expanded", default=500))
            sz_l.addWidget(self.h_e, 3, 1)
            l.addLayout(sz_l)
            
            self.auto_w = QCheckBox(self.i18n("island_auto_width"))
            self.auto_w.setChecked(self.cfg.get("island", "auto_width", default=True))
            self.auto_w.toggled.connect(lambda c: self.w_c.setEnabled(not c))
            self.w_c.setEnabled(not self.auto_w.isChecked())
            l.addWidget(self.auto_w)
            
            l.addStretch(); return w
        def _vt(self):
            w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(20,20,20,20); l.setSpacing(12)
            l.addWidget(self._l(self.i18n("city_label")))
            self.city=QLineEdit(self.cfg.get("city","")); l.addWidget(self.city)
            l.addWidget(self._l(self.i18n("api_key_field")))
            self.api=QLineEdit(self.cfg.get("api_key")); self.api.setEchoMode(QLineEdit.EchoMode.Password); l.addWidget(self.api)
            l.addStretch(); return w
        def _accel(self):
            w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(20,20,20,20); l.setSpacing(12)
            self.frb=QCheckBox(self.i18n("accel_free_ram")+" при бусте"); self.frb.setChecked(self.cfg.get("accelerator","free_ram_on_boost",default=True)); l.addWidget(self.frb)
            self.kb=QCheckBox(self.i18n("accel_kill_bloat")+" при бусте"); self.kb.setChecked(self.cfg.get("accelerator","kill_bloat",default=False)); l.addWidget(self.kb)
            l.addStretch(); return w
        def _updates(self):
            w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(20,20,20,20); l.setSpacing(12)
            self.upd_auto=QCheckBox(self.i18n("upd_auto"))
            self.upd_auto.setChecked(self.cfg.get("update","auto_check",default=True)); l.addWidget(self.upd_auto)
            l.addWidget(self._l(self.i18n("upd_interval")))
            self.upd_int=QComboBox()
            for m in (5,15,30,60,120,240): self.upd_int.addItem(f"{m} {self.i18n('upd_min')}",m)
            cur=int(self.cfg.get("update","interval_min",default=60))
            idx=self.upd_int.findData(cur)
            self.upd_int.setCurrentIndex(idx if idx>=0 else 3)
            l.addWidget(self.upd_int)
            self.upd_btn=QPushButton("🔄 "+self.i18n("upd_check")); self.upd_btn.setObjectName("primary")
            self.upd_btn.clicked.connect(self._check_now); l.addWidget(self.upd_btn)
            self.upd_status=QLabel(""); self.upd_status.setObjectName("sub"); self.upd_status.setWordWrap(True); l.addWidget(self.upd_status)
            l.addStretch(); return w
        def _check_now(self):
            if not self.main: return
            self.upd_btn.setEnabled(False)
            self.main._check_updates(manual=True, status_label=self.upd_status,
                on_finish=lambda: self.upd_btn.setEnabled(True))
        def _uninstall(self):
            mb=QMessageBox(self)
            mb.setWindowTitle(self.i18n("uninstall_confirm_title"))
            mb.setText(self.i18n("uninstall_confirm"))
            mb.setIcon(QMessageBox.Icon.Warning)
            yes=mb.addButton(self.i18n("uninstall_yes"),QMessageBox.ButtonRole.AcceptRole)
            mb.addButton(self.i18n("uninstall_no"),QMessageBox.ButtonRole.RejectRole)
            mb.exec()
            if mb.clickedButton()!=yes: return
            _log("uninstall requested by user")
            run_uninstall()
            QApplication.instance().quit()
        def _save(self):
            self.cfg.set("language",value=self.lang.currentData()); self.cfg.set("theme",value=self.theme.currentData())
            self.cfg.set("accent",value=self._accent)
            self.cfg.set("corner_radius",value=self.cr.value())
            self.cfg.set("city",value=self.city.text().strip()); self.cfg.set("api_key",value=self.api.text().strip())
            self.cfg.set("island","show_weather",value=self.isw.isChecked()); self.cfg.set("island","show_stats",value=self.iss.isChecked())
            self.cfg.set("island","opacity",value=self.iop.value())
            self.cfg.set("island","auto_width",value=self.auto_w.isChecked())
            self.cfg.set("island","w_collapsed",value=self.w_c.value())
            self.cfg.set("island","h_collapsed",value=self.h_c.value())
            self.cfg.set("island","w_expanded",value=self.w_e.value())
            self.cfg.set("island","h_expanded",value=self.h_e.value())
            self.cfg.set("accelerator","free_ram_on_boost",value=self.frb.isChecked()); self.cfg.set("accelerator","kill_bloat",value=self.kb.isChecked())
            self.cfg.set("update","auto_check",value=self.upd_auto.isChecked())
            self.cfg.set("update","interval_min",value=self.upd_int.currentData())
            self.cfg.save()
            if self.main: self.main.restart_upd_timer()
            want=self.as_.isChecked()
            if want!=is_autostart(): set_autostart(want)
            self.accept()

    class MainWindow(QMainWindow):
        def __init__(self,cfg):
            super().__init__()
            self.cfg=cfg; self.i18n=I18n(cfg.get("language"))
            self.worker=None; self.island=None; self.tray=None; self.watcher=None
            self._popups = []
            self._upd_checker=None; self._upd_dl=None; self._upd_label=None
            self.setWindowTitle(f"{self.i18n('app_name')} v{APP_V}"); self.resize(1000,720)
            if ICON.exists(): self.setWindowIcon(QIcon(str(ICON)))
            self._apply_theme(); self._build(); self._setup_tray(); self._setup_island(); self._setup_watcher()
            self._upd_timer=QTimer(self); self._upd_timer.timeout.connect(self._auto_upd_check)
            self.restart_upd_timer()
            QTimer.singleShot(6000,self._auto_upd_check)
        def _apply_theme(self):
            glass = self.cfg.get("theme")=="glass"
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, glass)
            self.setStyleSheet(qss(self.cfg.get("theme"),self.cfg.get("accent"),self.cfg.get("corner_radius",default=12)))
        def showEvent(self,e):
            super().showEvent(e)
            apply_acrylic(self, self.cfg.get("theme")=="glass")
        def _build(self):
            c=QWidget(); c.setObjectName("centralWidget"); self.setCentralWidget(c)
            l=QVBoxLayout(c); l.setContentsMargins(24,24,24,24); l.setSpacing(14)
            h=QHBoxLayout()
            if ICON.exists():
                lg=QLabel(); lg.setPixmap(QPixmap(str(ICON)).scaled(40,40,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)); h.addWidget(lg)
            tb=QVBoxLayout(); tb.setSpacing(0)
            t=QLabel(self.i18n("app_name")); t.setObjectName("title"); tb.addWidget(t)
            s=QLabel(self.i18n("tagline")); s.setObjectName("sub"); tb.addWidget(s)
            h.addLayout(tb); h.addStretch()
            self.sb=QPushButton("⚙ "+self.i18n("settings")); self.sb.clicked.connect(self._open_settings); h.addWidget(self.sb); l.addLayout(h)
            r=QHBoxLayout(); r.setSpacing(10)
            self.fb=QPushButton("📄 "+self.i18n("scan_file")); self.fb.setObjectName("primary"); self.fb.clicked.connect(self._scan_file)
            self.db=QPushButton("📁 "+self.i18n("scan_folder")); self.db.clicked.connect(self._scan_folder)
            self.tb2=QPushButton("⏹ "+self.i18n("stop")); self.tb2.setObjectName("danger"); self.tb2.setEnabled(False); self.tb2.clicked.connect(self._stop)
            r.addWidget(self.fb); r.addWidget(self.db); r.addWidget(self.tb2); r.addStretch(); l.addLayout(r)
            self.pb=QProgressBar(); self.pb.setValue(0); l.addWidget(self.pb)
            self.st=QLabel(self.i18n("ready")); self.st.setObjectName("sub"); l.addWidget(self.st)
            
            self.tabs=QTabWidget()
            
            # ДЕРЕВО РЕЗУЛЬТАТОВ С КНОПКОЙ СПРАВА
            res_widget = QWidget()
            res_layout = QVBoxLayout(res_widget)
            res_layout.setContentsMargins(0,0,0,0)
            
            top_bar = QHBoxLayout()
            self.clear_btn = QPushButton("🗑 " + self.i18n("clear"))
            self.clear_btn.setFixedWidth(120)
            self.clear_btn.clicked.connect(self._clear_results)
            top_bar.addStretch()
            top_bar.addWidget(self.clear_btn)
            res_layout.addLayout(top_bar)
            
            self.tbl = QTreeWidget()
            self.tbl.setHeaderLabels([
                self.i18n("file"), self.i18n("verdict"), 
                self.i18n("threats_count"), self.i18n("path"), ""
            ])
            self.tbl.header().setSectionResizeMode(0,QHeaderView.ResizeMode.ResizeToContents)
            self.tbl.header().setSectionResizeMode(1,QHeaderView.ResizeMode.ResizeToContents)
            self.tbl.header().setSectionResizeMode(2,QHeaderView.ResizeMode.ResizeToContents)
            self.tbl.header().setSectionResizeMode(3,QHeaderView.ResizeMode.Stretch)
            self.tbl.header().setSectionResizeMode(4,QHeaderView.ResizeMode.ResizeToContents)
            self.tbl.setAlternatingRowColors(True)
            
            self.tbl.itemExpanded.connect(self._on_item_expanded)
            self.tbl.itemCollapsed.connect(self._on_item_collapsed)
            
            res_layout.addWidget(self.tbl)
            self.tabs.addTab(res_widget,self.i18n("results"))
            
            self.logv=QTextEdit(); self.logv.setReadOnly(True); self.tabs.addTab(self.logv,self.i18n("log"))
            self.tabs.addTab(AccelWidget(self.cfg,self.i18n),self.i18n("tab_accel"))
            self.tabs.addTab(GraphicsWidget(self.cfg,self.i18n),self.i18n("tab_graphics"))
            l.addWidget(self.tabs,1)

        def _clear_results(self):
            self.tbl.clear()
            self.logv.clear()
            self.st.setText(self.i18n("ready"))

        def _on_item_expanded(self, item):
            w = self.tbl.itemWidget(item, 4)
            if isinstance(w, QPushButton): w.setText(self.i18n("collapse"))

        def _on_item_collapsed(self, item):
            w = self.tbl.itemWidget(item, 4)
            if isinstance(w, QPushButton): w.setText(self.i18n("expand"))

        def _setup_tray(self):
            if not self.cfg.get("features","tray_icon",default=True): return
            if not QSystemTrayIcon.isSystemTrayAvailable(): return
            ic=QIcon(str(ICON)) if ICON.exists() else QApplication.windowIcon()
            self.tray=QSystemTrayIcon(ic,self); m=QMenu()
            a_s=QAction(self.i18n("show"),self); a_s.triggered.connect(self._show_window)
            a_q=QAction(self.i18n("quit"),self); a_q.triggered.connect(self._real_quit)
            m.addAction(a_s); m.addSeparator(); m.addAction(a_q)
            self.tray.setContextMenu(m); self.tray.activated.connect(self._on_tray_activated); self.tray.show()
        def _on_tray_activated(self,reason):
            if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick): self._show_window()
        def _show_window(self):
            self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized | Qt.WindowState.WindowActive)
            self.showNormal(); self.show(); self.raise_(); self.activateWindow()
            if self.island: self.island._collapse()
        def _real_quit(self):
            if self.island: self.island.close()
            if self.tray: self.tray.hide()
            if self.watcher: self.watcher.stop()
            for p in self._popups: p.close()
            QApplication.instance().quit()
        def _setup_island(self):
            if not self.cfg.get("features","dynamic_island",default=True): return
            self.island=DynamicIsland(self.cfg,self.i18n)
            if not self.cfg.get("island","show_on_scan_only",default=False): self.island.show()
        def _setup_watcher(self):
            if not self.cfg.get("features","watcher",default=True): return
            self.watcher = DownloadWatcher()
            self.watcher.new_file.connect(self._on_new_download)
            self.watcher.start()
        def _on_new_download(self, filepath):
            popup = NotificationPopup(filepath, self.i18n)
            popup.show()
            self._popups.append(popup)
            popup.destroyed.connect(lambda: self._popups.remove(popup) if popup in self._popups else None)
        def _open_settings(self):
            d=Settings(self.cfg, main=self)
            if d.exec()==QDialog.DialogCode.Accepted:
                self.i18n.set_lang(self.cfg.get("language")); self._apply_theme()
                if self.island: self.island.close(); self.island.deleteLater(); self.island=None
                self._setup_island()
        def _scan_file(self):
            p,_=QFileDialog.getOpenFileNames(self,self.i18n("scan_file"))
            if p: self._start(p)
        def _scan_folder(self):
            p=QFileDialog.getExistingDirectory(self,self.i18n("scan_folder"))
            if p: self._start([p])
        def _start(self,targets):
            if self.worker and self.worker.isRunning(): return
            # НЕ ОЧИЩАЕМ ТАБЛИЦУ, чтобы сохранить историю
            self.logv.clear(); self.pb.setValue(0); self._busy(True)
            self.worker=ScanWorker(targets,self.cfg,self.i18n)
            self.worker.progress.connect(self._prog); self.worker.result.connect(self._res); self.worker.done.connect(self._fin)
            self.worker.start(); self._log(self.i18n("scan_started")+": "+", ".join(targets))
            if self.island: self.island.update_status(self.i18n("scanning"),0)
        def _stop(self):
            if self.worker: self.worker.stop()
        def _busy(self,b):
            self.fb.setEnabled(not b); self.db.setEnabled(not b); self.tb2.setEnabled(b); self.sb.setEnabled(not b)
        def _prog(self,cur,total,name):
            self.pb.setMaximum(total); self.pb.setValue(cur); pct=int(cur*100/max(total,1))
            self.st.setText(f"{self.i18n('scanning')} [{cur}/{total}] {name}")
            if self.island: self.island.update_status(name,pct)
            
        def _res(self,r):
            item = QTreeWidgetItem(self.tbl)
            item.setText(0, r["name"])
            
            v=r["verdict"]
            lb={"CLEAN":self.i18n("clean"),"SUSPICIOUS":self.i18n("suspicious"),"MALICIOUS":self.i18n("malicious"),"ERROR":"ERROR"}
            col={"CLEAN":"#00d4aa","SUSPICIOUS":"#ffb020","MALICIOUS":"#ff4757","ERROR":"#666"}
            
            item.setText(1, lb.get(v,v))
            item.setForeground(1, QColor(col.get(v,"#fff")))
            f=QFont(); f.setBold(True); item.setFont(1, f)
            
            threats_str = "-"
            vt = r.get("vt")
            h = r.get("heuristics")
            detections_list = []
            
            if vt and vt.get("found"):
                mal = vt.get("malicious",0)
                sus = vt.get("suspicious",0)
                tot = vt.get("total",0)
                if mal > 0 or sus > 0:
                    threats_str = f"{mal + sus} / {tot}"
                    detections_list = vt.get("detections", [])
            elif h and h.verdict != "CLEAN":
                threats_str = self.i18n("local_heuristics")
                detections_list = h.reasons
                
            item.setText(2, threats_str)
            item.setText(3, r["path"])
            
            if detections_list:
                for det in detections_list:
                    child = QTreeWidgetItem(item)
                    if ":" in det:
                        eng, thrt = det.split(":", 1)
                        child.setText(0, f"↳ {eng.strip()}")
                        child.setText(1, thrt.strip())
                    else:
                        child.setText(0, f"↳ {det}")
                
                btn = QPushButton(self.i18n("expand"))
                btn.setStyleSheet("QPushButton { padding: 2px 8px; font-size: 11px; margin: 2px; border-radius: 4px; }")
                btn.clicked.connect(lambda checked=False, i=item: i.setExpanded(not i.isExpanded()))
                self.tbl.setItemWidget(item, 4, btn)
                
                item.setExpanded(False)
                
            self.tbl.addTopLevelItem(item)
            self._log(f"{r['name']}: {lb.get(v,v)} | {threats_str}")
            
        def _fin(self,ok,msg):
            self._busy(False); self.st.setText(msg); self._log(msg)
            if self.island:
                self.island.update_status(msg,100)
                # Уведомление в острове показываем только если главное окно свернуто или скрыто
                if self.cfg.get("features","notifications",default=True) and not self.isVisible():
                    self.island.notify("Kestrel", msg)
            if ok and self.tray and self.cfg.get("features","notifications",default=True) and not self.isVisible():
                self.tray.showMessage("Kestrel",msg)
        def _log(self,t): self.logv.append(f"[{datetime.now().strftime('%H:%M:%S')}] {t}")
        def closeEvent(self,e):
            if self.cfg.get("features","tray_icon",default=True) and self.tray:
                e.ignore(); self.hide()
                if self.island: self.island.notify("Kestrel", "Свёрнуто в трей")
            else: e.accept()

        def restart_upd_timer(self):
            mins=max(5,int(self.cfg.get("update","interval_min",default=60)))
            self._upd_timer.start(mins*60*1000)
        def _auto_upd_check(self):
            if self.cfg.get("update","auto_check",default=True): self._check_updates(manual=False)
        def _upd_set_status(self,s):
            if self._upd_label:
                try: self._upd_label.setText(s)
                except Exception: pass
        def _check_updates(self, manual=False, status_label=None, on_finish=None):
            if self._upd_checker and self._upd_checker.isRunning():
                if on_finish: on_finish()
                return
            self._upd_label=status_label
            if manual: self._upd_set_status(self.i18n("upd_checking"))
            url=self.cfg.get("update","url",default=DEFAULT_UPD_URL) or DEFAULT_UPD_URL
            self._upd_checker=UpdateChecker(url)
            self._upd_checker.found.connect(lambda v,u,m=manual: self._upd_found(v,u,m))
            self._upd_checker.status.connect(lambda s,m=manual: self._upd_status_msg(s,m))
            if on_finish:
                self._upd_checker.status.connect(lambda s: on_finish())
                self._upd_checker.found.connect(lambda v,u: on_finish())
            self._upd_checker.start()
        def _upd_status_msg(self,s,manual):
            if s=="latest":
                if manual: self._upd_set_status(self.i18n("upd_latest"))
            else:
                self._log("update check: "+s)
                if manual: self._upd_set_status(self.i18n("upd_fail"))
        def _upd_found(self, ver, url, manual):
            self._upd_set_status("")
            self._log(f"update available: {ver}")
            self.showNormal(); self.show(); self.raise_()
            mb=QMessageBox(self)
            mb.setWindowTitle(self.i18n("upd_new"))
            mb.setText(f"🔔 {self.i18n('upd_new')} — Kestrel {ver}\n\n{self.i18n('upd_new_sub').format(v=ver)}")
            yes=mb.addButton(self.i18n("upd_download"),QMessageBox.ButtonRole.AcceptRole)
            mb.addButton(self.i18n("upd_later"),QMessageBox.ButtonRole.RejectRole)
            mb.exec()
            if mb.clickedButton()==yes: self._upd_download(url)
        def _upd_download(self, url):
            self._upd_set_status(self.i18n("upd_downloading"))
            self._upd_dl=UpdateDownloader(url)
            self._upd_dl.downloaded.connect(self._upd_install)
            self._upd_dl.failed.connect(lambda e: self._upd_set_status(self.i18n("upd_fail")+" ("+e+")"))
            self._upd_dl.start()
        def _upd_install(self, path):
            self._log("update: launching installer "+path)
            subprocess.Popen([sys.executable, path])
            QApplication.instance().quit()

    def main():
        app=QApplication(sys.argv); app.setApplicationName("Kestrel")
        if ICON.exists(): app.setWindowIcon(QIcon(str(ICON)))
        cfg=Config()
        splash=Splash()
        win=MainWindow(cfg)
        def _after_splash():
            if cfg.get("first_run",default=True): FirstRun(cfg).exec()
            if not cfg.get("features","start_minimized",default=False): win.show()
        splash.done_sig.connect(_after_splash)
        splash.start()
        sys.exit(app.exec())

    if __name__=="__main__": main()

except Exception as _e:
    tb=traceback.format_exc()
    _log("FATAL:\n"+tb); sys.exit(1)
'''
def install_deps():
    print("\n📦 Installing dependencies...")
    deps=["PyQt6>=6.6","vt-py>=0.18","requests>=2.31","pefile>=2023.2.7","psutil>=5.9","watchdog>=4.0","Pillow>=10.0"]
    try:
        subprocess.check_call([sys.executable,"-m","pip","install","--upgrade",*deps],stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
        print("✓ Dependencies installed")
    except subprocess.CalledProcessError: print("❌ pip install failed"); sys.exit(1)

def close_running():
    try:
        import psutil
    except ImportError:
        return
    me=os.getpid()
    target=str(APP_DIR/"main.py").lower()
    victims=[]
    for p in psutil.process_iter(["pid","cmdline"]):
        try:
            if p.info["pid"]==me: continue
            cmd=" ".join(p.info["cmdline"] or []).lower()
            if "main.py" in cmd and target in cmd:
                victims.append(p)
        except Exception: pass
    if not victims: return
    print(f"  ⏹ Останавливаю запущенный Kestrel ({len(victims)} шт.)...")
    for p in victims:
        try: p.terminate()
        except Exception: pass
    gone,alive=psutil.wait_procs(victims,timeout=5)
    for p in alive:
        try: p.kill()
        except Exception: pass
    time.sleep(1)
    print("  ✓ Старая версия закрыта")

def write_files():
    APP_DIR.mkdir(parents=True,exist_ok=True)
    for name,c in [("config.py",CONFIG_PY),("i18n.py",I18N_PY),("engine.py",ENGINE_PY),("main.py",MAIN_PY)]:
        (APP_DIR/name).write_text(c,encoding="utf-8"); print(f"  ✓ {name}")

def gen_icons():
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QPixmap,QPainter,QColor,QFont,QPainterPath,QBrush,QLinearGradient
    from PyQt6.QtCore import Qt,QRectF
    _=QApplication.instance() or QApplication(sys.argv)
    size=256; pm=QPixmap(size,size); pm.fill(Qt.GlobalColor.transparent)
    p=QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    g=QLinearGradient(0,0,size,size); g.setColorAt(0,QColor("#00d4aa")); g.setColorAt(1,QColor("#0088ff"))
    path=QPainterPath(); path.addRoundedRect(QRectF(0,0,size,size),52,52)
    p.setBrush(QBrush(g)); p.setPen(Qt.PenStyle.NoPen); p.drawPath(path)
    p.setPen(QColor("#0a0e1a")); p.setFont(QFont("Arial",150,QFont.Weight.Black))
    p.drawText(QRectF(0,-12,size,size),Qt.AlignmentFlag.AlignCenter,"K"); p.end()
    pm.save(str(APP_DIR/"icon.png"))
    try:
        from PIL import Image
        img=Image.open(str(APP_DIR/"icon.png"))
        img.save(str(APP_DIR/"icon.ico"),format="ICO",sizes=[(16,16),(32,32),(48,48),(256,256)])
    except Exception: pass

def main():
    print("="*58); print(f"   🦅  KESTREL v{APP_VERSION}  ·  installer"); print("="*58)
    install_deps()
    close_running()
    write_files(); gen_icons()
    print("\n✅ v0.5.9 installed! Запуск...")
    main_py=APP_DIR/"main.py"
    if platform.system()=="Windows":
        pw=Path(sys.executable).parent/"pythonw.exe"
        if not pw.exists(): pw=Path(sys.executable)
        subprocess.Popen([str(pw),str(main_py)],cwd=str(APP_DIR),creationflags=0x08000000)
    else: subprocess.Popen([sys.executable,str(main_py)],cwd=str(APP_DIR))

if __name__=="__main__": main()