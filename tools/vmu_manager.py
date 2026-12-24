#!/usr/bin/env python3
import os, sys, time, math, struct, shutil, datetime, subprocess
import pygame
from pygame._sdl2.video import Texture

VMU_SIZE, BLOCK_SIZE, TOTAL_BLOCKS = 128 * 1024, 512, 256
ROOT_BLOCK, FAT_BLOCK, DIR_START, DIR_BLOCKS, USER_BLOCKS = 255, 254, 253, 13, 200
FAT_UNALLOC, FAT_LAST = 0xFFFC, 0xFFFA

def calc_vms_crc(data: bytes) -> int:
    crc = 0
    for i, b in enumerate(data):
        val = 0 if (0x46 <= i <= 0x47) else b
        crc ^= (val << 8)
        for _ in range(8):
            crc = (((crc << 1) ^ 0x1021) & 0xFFFF) if (crc & 0x8000) else ((crc << 1) & 0xFFFF)
    return crc

def bcd_byte(v: int) -> int: return ((v // 10) << 4) | (v % 10)
def from_bcd(b: int) -> int: return ((b >> 4) * 10) + (b & 0x0F)

def repair_vmu_root(buf: bytearray):
    root = ROOT_BLOCK * BLOCK_SIZE
    buf[root:root + 16] = b"U" * 16
    buf[root + 0x10:root + 0x15] = bytes([0x01, 0xFF, 0xFF, 0xFF, 0x64])
    struct.pack_into("<HHHHHHH", buf, root + 0x40, 255, 0, 255, FAT_BLOCK, 1, DIR_START, DIR_BLOCKS)
    buf[root + 0x4E] = 5
    struct.pack_into("<HH", buf, root + 0x50, USER_BLOCKS, 31)
    buf[root + 0x56] = 0x80

def format_vmu_image() -> bytearray:
    buf = bytearray(VMU_SIZE)
    root = ROOT_BLOCK * BLOCK_SIZE
    now = datetime.datetime.now()
    buf[root + 0x30:root + 0x38] = bytes([
        bcd_byte(now.year // 100), bcd_byte(now.year % 100), bcd_byte(now.month), bcd_byte(now.day),
        bcd_byte(now.hour), bcd_byte(now.minute), bcd_byte(now.second), now.weekday()
    ])
    repair_vmu_root(buf)
    fat = FAT_BLOCK * BLOCK_SIZE
    for i in range(TOTAL_BLOCKS): struct.pack_into("<H", buf, fat + i * 2, FAT_UNALLOC)
    for b in range(DIR_START, DIR_START - DIR_BLOCKS, -1):
        struct.pack_into("<H", buf, fat + b * 2, FAT_LAST if b == (DIR_START - DIR_BLOCKS + 1) else (b - 1))
    struct.pack_into("<H", buf, fat + FAT_BLOCK * 2, FAT_LAST)
    struct.pack_into("<H", buf, fat + ROOT_BLOCK * 2, FAT_LAST)
    return buf

class VmuCard:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not os.path.exists(path) or os.path.getsize(path) != VMU_SIZE:
            self.data = format_vmu_image()
            self.save_raw()
        else:
            with open(path, "rb") as f:
                self.data = bytearray(f.read())
            if struct.unpack_from("<H", self.data, ROOT_BLOCK * BLOCK_SIZE + 0x50)[0] != USER_BLOCKS:
                repair_vmu_root(self.data)
                self.save_raw()

    def save_raw(self):
        tmp = self.path + ".tmp"
        with open(tmp, "wb") as f: f.write(self.data)
        os.replace(tmp, self.path)

    def create_backup(self, tag="auto") -> str:
        bdir = os.path.join(os.path.dirname(self.path), "vmu_backups")
        os.makedirs(bdir, exist_ok=True)
        bpath = os.path.join(bdir, f"vmu_a1_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{tag}.bin")
        with open(bpath, "wb") as f: f.write(self.data)
        snaps = sorted([os.path.join(bdir, x) for x in os.listdir(bdir) if x.endswith(".bin")])
        for old in snaps[:-15]:
            try: os.remove(old)
            except Exception: pass
        return bpath

    def _fat_get(self, blk: int) -> int:
        return struct.unpack_from("<H", self.data, FAT_BLOCK * BLOCK_SIZE + blk * 2)[0]

    def _fat_set(self, blk: int, val: int):
        struct.pack_into("<H", self.data, FAT_BLOCK * BLOCK_SIZE + blk * 2, val)

    def free_blocks(self) -> int:
        return sum(1 for b in range(USER_BLOCKS) if self._fat_get(b) == FAT_UNALLOC)

    def list_entries(self):
        entries = []
        for d in range(DIR_BLOCKS):
            base = (DIR_START - d) * BLOCK_SIZE
            for slot in range(16):
                off = base + slot * 32
                ftype = self.data[off]
                if ftype == 0x00: continue
                first_blk = struct.unpack_from("<H", self.data, off + 2)[0]
                fname = self.data[off + 4:off + 16].rstrip(b"\x00 ").decode("ascii", errors="replace")
                ts = self.data[off + 16:off + 24]
                try:
                    yr = from_bcd(ts[0]) * 100 + from_bcd(ts[1])
                    dt_str = f"{yr:04d}-{from_bcd(ts[2]):02d}-{from_bcd(ts[3]):02d} {from_bcd(ts[4]):02d}:{from_bcd(ts[5]):02d}"
                except Exception: dt_str = "----"
                size_blks = struct.unpack_from("<H", self.data, off + 24)[0]
                hdr_off = struct.unpack_from("<H", self.data, off + 26)[0]
                raw_vms = self.read_chain(first_blk, size_blks)
                desc = raw_vms[0:16].rstrip(b"\x00 ").decode("ascii", errors="replace") if len(raw_vms) >= 0x80 else ""
                icon_surf = self._decode_icon(raw_vms) if len(raw_vms) >= 0x80 + 512 else None
                entries.append({
                    "dir_off": off, "ftype": ftype, "copy": self.data[off + 1],
                    "first_blk": first_blk, "name": fname, "date": dt_str,
                    "blocks": size_blks, "hdr_off": hdr_off, "desc": desc,
                    "icon": icon_surf, "raw": raw_vms
                })
        return entries

    def _decode_icon(self, vms: bytes):
        pal = []
        for i in range(16):
            c = struct.unpack_from("<H", vms, 0x60 + i * 2)[0]
            a, r, g, b = ((c >> 12) & 0xF) * 17, ((c >> 8) & 0xF) * 17, ((c >> 4) & 0xF) * 17, (c & 0xF) * 17
            pal.append((r, g, b, a if a > 0 else 255))
        surf = pygame.Surface((32, 32), pygame.SRCALPHA)
        for y in range(32):
            for x in range(0, 32, 2):
                byte = vms[0x80 + y * 16 + (x // 2)]
                surf.set_at((x, y), pal[(byte >> 4) & 0xF])
                surf.set_at((x + 1, y), pal[byte & 0xF])
        return pygame.transform.scale(surf, (56, 56))

    def read_chain(self, first_blk: int, count: int) -> bytes:
        out, cur, vis = bytearray(), first_blk, set()
        while 0 <= cur < USER_BLOCKS and cur not in vis and len(out) < count * BLOCK_SIZE:
            vis.add(cur)
            out += self.data[cur * BLOCK_SIZE:(cur + 1) * BLOCK_SIZE]
            nxt = self._fat_get(cur)
            if nxt in (FAT_LAST, FAT_UNALLOC): break
            cur = nxt
        return bytes(out)

    def delete_entry(self, entry: dict):
        self.create_backup("del")
        cur, vis = entry["first_blk"], set()
        while 0 <= cur < USER_BLOCKS and cur not in vis:
            vis.add(cur)
            nxt = self._fat_get(cur)
            self._fat_set(cur, FAT_UNALLOC)
            self.data[cur * BLOCK_SIZE:(cur + 1) * BLOCK_SIZE] = b"\x00" * BLOCK_SIZE
            if nxt in (FAT_LAST, FAT_UNALLOC): break
            cur = nxt
        self.data[entry["dir_off"]:entry["dir_off"] + 32] = b"\x00" * 32
        self.save_raw()

    def write_vms(self, fname: str, vms_bytes: bytes, ftype: int = 0x33, copy_flag: int = 0x00, hdr_off: int = 0):
        clean_name = fname[:12].rstrip("\x00 ")
        for e in self.list_entries():
            if e["name"] == clean_name:
                self.delete_entry(e)
                break
        needed = (len(vms_bytes) + BLOCK_SIZE - 1) // BLOCK_SIZE
        if needed == 0 or needed > self.free_blocks():
            raise RuntimeError(f"Недостаточно блоков VMU ({needed} / {self.free_blocks()})")
        free_slot = None
        for d in range(DIR_BLOCKS):
            base = (DIR_START - d) * BLOCK_SIZE
            for s in range(16):
                if self.data[base + s * 32] == 0x00:
                    free_slot = base + s * 32; break
            if free_slot is not None: break
        if free_slot is None: raise RuntimeError("Каталог VMU заполнен")
        self.create_backup("imp")
        free_blks = [b for b in range(USER_BLOCKS - 1, -1, -1) if self._fat_get(b) == FAT_UNALLOC][:needed]
        padded = vms_bytes.ljust(needed * BLOCK_SIZE, b"\x00")
        for idx, blk in enumerate(free_blks):
            self.data[blk * BLOCK_SIZE:(blk + 1) * BLOCK_SIZE] = padded[idx * BLOCK_SIZE:(idx + 1) * BLOCK_SIZE]
            self._fat_set(blk, FAT_LAST if idx == len(free_blks) - 1 else free_blks[idx + 1])
        now = datetime.datetime.now()
        self.data[free_slot], self.data[free_slot + 1] = ftype, copy_flag
        struct.pack_into("<H", self.data, free_slot + 2, free_blks[0])
        self.data[free_slot + 4:free_slot + 16] = clean_name.ljust(12, "\x00").encode("ascii", errors="replace")[:12]
        self.data[free_slot + 16:free_slot + 24] = bytes([
            bcd_byte(now.year // 100), bcd_byte(now.year % 100), bcd_byte(now.month), bcd_byte(now.day),
            bcd_byte(now.hour), bcd_byte(now.minute), bcd_byte(now.second), now.weekday()
        ])
        struct.pack_into("<HH", self.data, free_slot + 24, needed, hdr_off)
        self.save_raw()

def import_vmi_or_vms(card: VmuCard, file_path: str) -> str:
    if os.path.splitext(file_path)[1].lower() == ".vmi":
        with open(file_path, "rb") as f: vmi = f.read()
        if len(vmi) < 108: raise RuntimeError("Повреждённый .VMI")
        res_name = vmi[0x50:0x58].rstrip(b"\x00 ").decode("ascii", errors="replace")
        vmu_fname = vmi[0x58:0x64].rstrip(b"\x00 ").decode("ascii", errors="replace") or res_name
        mode_bits = struct.unpack_from("<H", vmi, 0x64)[0]
        ftype = 0xCC if (mode_bits & 0x02) else 0x33
        copy_flag = 0xFF if (mode_bits & 0x01) else 0x00
        fsize = struct.unpack_from("<I", vmi, 0x68)[0]
        folder = os.path.dirname(file_path)
        vms_path = next((os.path.join(folder, c) for c in os.listdir(folder) if c.lower() in ((res_name + ".vms").lower(), (os.path.splitext(os.path.basename(file_path))[0] + ".vms").lower())), None)
        if not vms_path: raise RuntimeError(f"Не найден файл {res_name}.VMS")
        with open(vms_path, "rb") as f: vms_data = f.read()
        if 0 < fsize < len(vms_data): vms_data = vms_data[:fsize]
        card.write_vms(vmu_fname, vms_data, ftype=ftype, copy_flag=copy_flag, hdr_off=(1 if ftype == 0xCC else 0))
        return vmu_fname
    with open(file_path, "rb") as f: vms_data = f.read()
    vmu_fname = os.path.splitext(os.path.basename(file_path))[0][:12]
    card.write_vms(vmu_fname, vms_data)
    return vmu_fname

def export_entry_vmi_vms(entry: dict, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    base = entry["name"].strip() or "ECCO_SAVE"
    if "." in base:
        stem, ext = base.split(".", 1)
        clean_ext = "".join(c if c.isalnum() else "S" for c in ext)[:3]
        res_str = (stem[:5] + clean_ext)[:8]
    else:
        res_str = base[:8]
    res = res_str.ljust(8, "\x00").encode("ascii", errors="replace")
    vms_bytes = bytearray(entry["raw"])
    if len(vms_bytes) >= 0x48: struct.pack_into("<H", vms_bytes, 0x46, calc_vms_crc(vms_bytes))
    vmi = bytearray(108)
    for i in range(4): vmi[i] = res[i] ^ b"SEGA"[i]
    vmi[0x04:0x24] = b"Ecco PC Port VMU Export".ljust(32, b" ")
    vmi[0x24:0x44] = b"DolphinPS2 Ecco Recomp".ljust(32, b" ")
    now = datetime.datetime.now()
    struct.pack_into("<H", vmi, 0x44, now.year)
    vmi[0x46:0x4C] = bytes([now.month, now.day, now.hour, now.minute, now.second, now.weekday()])
    struct.pack_into("<HH", vmi, 0x4C, 1, 1)
    vmi[0x50:0x58], vmi[0x58:0x64] = res, base[:12].ljust(12, "\x00").encode("ascii", errors="replace")
    struct.pack_into("<HI", vmi, 0x64, (0x02 if entry["ftype"] == 0xCC else 0) | (0x01 if entry["copy"] else 0), len(vms_bytes))
    vmi_out = os.path.join(out_dir, f"{base}.VMI")
    with open(vmi_out, "wb") as f: f.write(vmi)
    with open(os.path.join(out_dir, f"{res_str}.VMS"), "wb") as f: f.write(vms_bytes)
    return vmi_out

def pick_file_dialog(title: str, save_dir=False) -> str:
    if os.name == "nt":
        ps = "Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms." + ("FolderBrowserDialog; if($d.ShowDialog() -eq 'OK'){Write-Output $d.SelectedPath}" if save_dir else "OpenFileDialog; $d.Filter='VMU (*.vmi;*.vms)|*.vmi;*.vms|All (*.*)|*.*'; if($d.ShowDialog() -eq 'OK'){Write-Output $d.FileName}")
        return subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True).stdout.strip()
    cmds = (["zenity", "--file-selection", "--directory", f"--title={title}"], ["kdialog", "--getexistingdirectory", os.path.expanduser("~")]) if save_dir else (["zenity", "--file-selection", f"--title={title}"], ["kdialog", "--getopenfilename", os.path.expanduser("~"), "*.vmi *.vms *.VMI *.VMS"])
    for c in cmds:
        if shutil.which(c[0]): return subprocess.run(c, capture_output=True, text=True).stdout.strip()
    return ""

class VmuManagerOverlay:
    def __init__(self, base_dir: str, snd_sel=None, snd_ok=None, snd_back=None):
        self.base_dir, self.snd_sel, self.snd_ok, self.snd_back = base_dir, snd_sel, snd_ok, snd_back
        self.active, self.prof_idx, self.sel_row, self.action_idx = False, 1, 0, 0
        self.status_msg, self.status_col = "", (165, 230, 255)
        self.f_title = pygame.font.SysFont("DejaVu Sans", 34, bold=True)
        self.f_sub = pygame.font.SysFont("DejaVu Sans", 22, bold=True)
        self.f_row = pygame.font.SysFont("DejaVu Sans", 23, bold=True)
        self.f_small = pygame.font.SysFont("DejaVu Sans", 19)
        self.actions = ["ИМПОРТ / IMPORT (.VMI/.VMS)", "ЭКСПОРТ / EXPORT (.VMI/.VMS)", "В ДРУГОЙ ПРОФИЛЬ / COPY PROFILE", "БЭКАП / BACKUP CARD", "ОТКАТ / RESTORE BACKUP", "УДАЛИТЬ / DELETE SLOT"]
        self.cards, self.entries = {}, []

    def open(self, initial_prof: int):
        self.active, self.prof_idx, self.sel_row, self.action_idx = True, initial_prof, 0, 0
        self.reload()
        self.status_msg, self.status_col = "VMU A1 SAVE MANAGER  •  АВТОБЭКАП АКТИВЕН / AUTO-BACKUP ACTIVE", (165, 230, 255)

    def close(self): self.active = False

    def reload(self):
        for i, p in enumerate(("europe", "paradox_rus")):
            self.cards[i] = VmuCard(os.path.join(self.base_dir, "profiles", p, "dreamcomp", "ecco", "vmu_a1.bin"))
        self.entries = self.cards[self.prof_idx].list_entries()
        if self.sel_row >= len(self.entries): self.sel_row = max(0, len(self.entries) - 1)

    def run_action(self):
        card, other_idx = self.cards[self.prof_idx], 1 - self.prof_idx
        try:
            if self.action_idx == 0:
                p = pick_file_dialog("Выберите .VMI или .VMS")
                if not p: return
                fn = import_vmi_or_vms(card, p); self.reload(); self.status_msg = f"ИМПОРТИРОВАНО: {fn}"
            elif self.action_idx == 1:
                if not self.entries: raise RuntimeError("Карта пуста")
                d = pick_file_dialog("Папка для экспорта", save_dir=True)
                if not d: return
                res = export_entry_vmi_vms(self.entries[self.sel_row], d); self.status_msg = f"ЭКСПОРТ / EXPORTED: {os.path.basename(res)}"
            elif self.action_idx == 2:
                if not self.entries: raise RuntimeError("Нет слота")
                e = self.entries[self.sel_row]
                self.cards[other_idx].write_vms(e["name"], e["raw"], ftype=e["ftype"], copy_flag=e["copy"], hdr_off=e["hdr_off"])
                self.reload(); self.status_msg = f"СКОПИРОВАНО / COPIED -> {'EUROPE' if other_idx == 0 else 'PARADOX RUS'}"
            elif self.action_idx == 3:
                bp = card.create_backup("manual"); self.status_msg = f"БЭКАП / BACKUP: {os.path.basename(bp)}"
            elif self.action_idx == 4:
                bdir = os.path.join(os.path.dirname(card.path), "vmu_backups")
                snaps = sorted([os.path.join(bdir, x) for x in os.listdir(bdir) if x.endswith(".bin")]) if os.path.isdir(bdir) else []
                if not snaps: raise RuntimeError("Бэкапы не найдены")
                shutil.copy2(snaps[-1], card.path); self.reload(); self.status_msg = f"ОТКАТ / RESTORED: {os.path.basename(snaps[-1])}"
            elif self.action_idx == 5:
                if not self.entries: raise RuntimeError("Карта пуста")
                nm = self.entries[self.sel_row]["name"]; card.delete_entry(self.entries[self.sel_row]); self.reload(); self.status_msg = f"УДАЛЕНО / DELETED: {nm}"
            self.status_col = (140, 255, 185); self.snd_ok and self.snd_ok.play()
        except Exception as ex:
            self.status_msg, self.status_col = f"ОШИБКА: {str(ex)[:60]}", (255, 135, 135); self.snd_back and self.snd_back.play()

    def handle_key(self, key):
        if key in (pygame.K_ESCAPE, pygame.K_F3): self.snd_back and self.snd_back.play(); self.close()
        elif key in (pygame.K_TAB, pygame.K_q, pygame.K_e): self.prof_idx, self.sel_row = 1 - self.prof_idx, 0; self.reload(); self.snd_sel and self.snd_sel.play()
        elif key in (pygame.K_LEFT, pygame.K_a): self.action_idx = (self.action_idx - 1) % len(self.actions); self.snd_sel and self.snd_sel.play()
        elif key in (pygame.K_RIGHT, pygame.K_d): self.action_idx = (self.action_idx + 1) % len(self.actions); self.snd_sel and self.snd_sel.play()
        elif key in (pygame.K_UP, pygame.K_w) and self.entries: self.sel_row = (self.sel_row - 1) % len(self.entries); self.snd_sel and self.snd_sel.play()
        elif key in (pygame.K_DOWN, pygame.K_s) and self.entries: self.sel_row = (self.sel_row + 1) % len(self.entries); self.snd_sel and self.snd_sel.play()
        elif key in (pygame.K_RETURN, pygame.K_SPACE): self.run_action()

    def handle_click(self, pos):
        px, py = pos
        if not (240 <= px <= 2320 and 140 <= py <= 1300): self.snd_back and self.snd_back.play(); self.close(); return
        if 240 <= py <= 305:
            if 300 <= px <= 820 and self.prof_idx != 0: self.prof_idx, self.sel_row = 0, 0; self.reload(); self.snd_sel and self.snd_sel.play()
            elif 850 <= px <= 1370 and self.prof_idx != 1: self.prof_idx, self.sel_row = 1, 0; self.reload(); self.snd_sel and self.snd_sel.play()
            elif 1880 <= px <= 2270: self.snd_back and self.snd_back.play(); self.close()
        elif 340 <= py <= 980 and 0 <= (py - 340) // 80 < len(self.entries):
            self.sel_row = (py - 340) // 80; self.snd_sel and self.snd_sel.play()
        elif 1020 <= py <= 1160 and 300 <= px <= 2280:
            aidx = ((py - 1020) // 70) * 3 + ((px - 300) // 660)
            if 0 <= aidx < len(self.actions): self.action_idx = aidx; self.run_action()

    def draw(self, renderer, t_anim: float):
        W, H = 2560, 1440
        surf = pygame.Surface((W, H), pygame.SRCALPHA); surf.fill((4, 14, 28, 185))
        panel = pygame.Rect(240, 140, 2080, 1160)
        pygame.draw.rect(surf, (8, 28, 52, 232), panel, border_radius=22)
        pygame.draw.rect(surf, (0, 229, 255, 190), panel, width=3, border_radius=22)
        surf.blit(self.f_title.render("КАРТА ПАМЯТИ VMU (A1)  •  VMU MANAGER", True, (195, 245, 255)), (300, 175))
        info = self.f_sub.render(f"СВОБОДНО: {self.cards[self.prof_idx].free_blocks()}/{USER_BLOCKS} БЛ. | [TAB/LB-RB] ПРОФИЛЬ | [ESC/B] ЗАКРЫТЬ", True, (130, 215, 245))
        surf.blit(info, (2260 - info.get_width(), 185))
        for i, pname in enumerate(("ПРОФИЛЬ: EUROPE (EN/FR/DE/ES)", "ПРОФИЛЬ: PARADOX RUS")):
            r = pygame.Rect(300 + i * 550, 240, 520, 62); act = (self.prof_idx == i)
            pygame.draw.rect(surf, (0, 175, 215, 130) if act else (14, 42, 74, 150), r, border_radius=12)
            pygame.draw.rect(surf, (0, 235, 255, 240) if act else (70, 140, 180, 120), r, width=2, border_radius=12)
            lbl = self.f_sub.render(pname, True, (240, 252, 255) if act else (150, 195, 220))
            surf.blit(lbl, (r.centerx - lbl.get_width() // 2, r.centery - lbl.get_height() // 2))
        rc = pygame.Rect(1880, 240, 380, 62)
        pygame.draw.rect(surf, (140, 45, 65, 170), rc, border_radius=12); pygame.draw.rect(surf, (255, 130, 150, 200), rc, width=2, border_radius=12)
        lc = self.f_sub.render("ЗАКРЫТЬ / CLOSE [ESC]", True, (255, 220, 225)); surf.blit(lc, (rc.centerx - lc.get_width() // 2, rc.centery - lc.get_height() // 2))
        lb = pygame.Rect(300, 330, 1960, 660)
        pygame.draw.rect(surf, (5, 18, 36, 200), lb, border_radius=14); pygame.draw.rect(surf, (45, 130, 175, 130), lb, width=2, border_radius=14)
        if not self.entries:
            et1 = self.f_sub.render("КАРТА ПАМЯТИ ПУСТА — ИМПОРТИРУЙТЕ .VMI/.VMS ИЛИ НАЧНИТЕ НОВУЮ ИГРУ", True, (150, 208, 240))
            et2 = self.f_small.render("MEMORY CARD IS EMPTY — IMPORT .VMI/.VMS OR START A NEW GAME", True, (105, 165, 200))
            surf.blit(et1, (lb.centerx - et1.get_width() // 2, lb.centery - 34))
            surf.blit(et2, (lb.centerx - et2.get_width() // 2, lb.centery + 8))
        else:
            for idx, ent in enumerate(self.entries[:8]):
                rr = pygame.Rect(316, 342 + idx * 80, 1928, 72); is_s = (idx == self.sel_row)
                pygame.draw.rect(surf, (0, 165, 210, 115) if is_s else (12, 34, 60, 130), rr, border_radius=10)
                if is_s: pygame.draw.rect(surf, (0, 240, 255, 230), rr, width=2, border_radius=10)
                if ent["icon"]: surf.blit(ent["icon"], (rr.x + 14, rr.y + 8))
                else: pygame.draw.rect(surf, (25, 75, 115), (rr.x + 14, rr.y + 8, 56, 56), border_radius=6)
                tn = self.f_row.render(f"{ent['name']}   —   {ent['desc']}", True, (240, 252, 255) if is_s else (185, 225, 245))
                tm = self.f_small.render(f"{ent['blocks']} БЛ.   |   {ent['date']}", True, (145, 215, 245))
                surf.blit(tn, (rr.x + 88, rr.y + 20)); surf.blit(tm, (rr.right - tm.get_width() - 24, rr.y + 23))
        for aidx, act in enumerate(self.actions):
            br = pygame.Rect(300 + (aidx % 3) * 660, 1020 + (aidx // 3) * 70, 640, 58); is_a = (aidx == self.action_idx)
            pygame.draw.rect(surf, (0, 185, 225, 155) if is_a else (14, 44, 78, 175), br, border_radius=12)
            pygame.draw.rect(surf, (160, 248, 255, 245) if is_a else (65, 145, 185, 140), br, width=2, border_radius=12)
            at = self.f_sub.render(act, True, (255, 255, 255) if is_a else (175, 220, 240))
            surf.blit(at, (br.centerx - at.get_width() // 2, br.centery - at.get_height() // 2))
        st = self.f_sub.render(self.status_msg, True, self.status_col); surf.blit(st, (W // 2 - st.get_width() // 2, 1205))
        tex = Texture.from_surface(renderer, surf); tex.blend_mode = pygame.BLENDMODE_BLEND; renderer.blit(tex, dest=pygame.Rect(0, 0, W, H))
