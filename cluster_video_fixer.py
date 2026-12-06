#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cluster 動画修正＆圧縮ツール（複数連結対応）
- 複数動画を1本に連結
- 負のタイムスタンプを修正
- CCK VideoPlayer用に100MB以内へ自動圧縮
"""

import os
import sys
import subprocess
import threading
import tempfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

APP_TITLE = "Cluster 動画修正＆圧縮ツール"
WINDOW_SIZE = "580x480"
DEFAULT_TARGET_MB = 95

def find_ffmpeg():
    # PyInstaller onefile 対応
    if getattr(sys, 'frozen', False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).parent
    
    local_ffmpeg = base_path / "ffmpeg.exe"
    if local_ffmpeg.exists():
        return str(local_ffmpeg)
    
    # 同じフォルダにも確認
    same_dir = Path(sys.executable).parent / "ffmpeg.exe" if getattr(sys, 'frozen', False) else Path(__file__).parent / "ffmpeg.exe"
    if same_dir.exists():
        return str(same_dir)
    
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return "ffmpeg"
    except Exception:
        return None

def get_duration(ffmpeg_path, input_path):
    try:
        cmd = [ffmpeg_path, "-i", str(input_path), "-f", "null", "-"]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        for line in result.stderr.splitlines():
            if "Duration:" in line:
                time_str = line.split("Duration:")[1].split(",")[0].strip()
                h, m, s = time_str.split(":")
                return float(h) * 3600 + float(m) * 60 + float(s)
    except Exception:
        pass
    return None

class ClusterFixApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.resizable(False, False)
        
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (580 // 2)
        y = (self.root.winfo_screenheight() // 2) - (480 // 2)
        self.root.geometry(f"+{x}+{y}")
        
        self.file_list = []
        self.ffmpeg_path = find_ffmpeg()
        
        self.setup_ui()
        self.check_ffmpeg()

    def setup_ui(self):
        main = ttk.Frame(self.root, padding=15)
        main.pack(fill=tk.BOTH, expand=True)
        
        title = ttk.Label(main, text="Cluster 動画修正＆圧縮ツール", font=("", 16, "bold"))
        title.pack(pady=(0, 5))
        
        subtitle = ttk.Label(
            main,
            text="複数動画を連結 + タイムスタンプ修正 + 100MB以内に自動圧縮",
            foreground="gray"
        )
        subtitle.pack(pady=(0, 10))
        
        # ファイルリスト
        file_frame = ttk.LabelFrame(main, text="動画ファイル（複数選択可）", padding=10)
        file_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.listbox = tk.Listbox(file_frame, height=8, selectmode=tk.EXTENDED)
        self.listbox.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        scrollbar = ttk.Scrollbar(file_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.config(yscrollcommand=scrollbar.set)
        
        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame, text="動画を追加", command=self.add_files).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="選択を削除", command=self.remove_selected).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="全部クリア", command=self.clear_all).pack(side=tk.LEFT, padx=2)
        
        # 圧縮設定
        comp_frame = ttk.LabelFrame(main, text="圧縮設定", padding=10)
        comp_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(comp_frame, text="目標サイズ（MB）:").pack(side=tk.LEFT)
        self.target_var = tk.StringVar(value=str(DEFAULT_TARGET_MB))
        ttk.Entry(comp_frame, textvariable=self.target_var, width=8).pack(side=tk.LEFT, padx=5)
        ttk.Label(comp_frame, text="※ 95推奨（100MB超えるとCCKで表示されない）").pack(side=tk.LEFT, padx=5)
        
        # 変換ボタン
        self.convert_btn = ttk.Button(main, text="連結＆修正＆圧縮する", command=self.start_convert, state=tk.DISABLED)
        self.convert_btn.pack(pady=10, ipadx=20, ipady=5)
        
        self.status_label = ttk.Label(main, text="準備完了", foreground="green")
        self.status_label.pack(pady=2)
        
        self.progress = ttk.Progressbar(main, mode="indeterminate", length=480)
        self.progress.pack(pady=5)

    def check_ffmpeg(self):
        if not self.ffmpeg_path:
            self.status_label.config(text="ffmpeg が見つかりません", foreground="red")
            messagebox.showerror("エラー", "ffmpeg.exe が見つかりません。\n同じフォルダに置いてください。")
        else:
            self.status_label.config(text="ffmpeg 検出済み", foreground="green")

    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="動画を選択（複数可）",
            filetypes=[("動画ファイル", "*.mp4 *.mov *.mkv *.avi"), ("すべてのファイル", "*.*")]
        )
        for p in paths:
            if p not in self.file_list:
                self.file_list.append(p)
                self.listbox.insert(tk.END, Path(p).name)
        self.update_button_state()

    def remove_selected(self):
        selected = list(self.listbox.curselection())
        for i in reversed(selected):
            del self.file_list[i]
            self.listbox.delete(i)
        self.update_button_state()

    def clear_all(self):
        self.file_list.clear()
        self.listbox.delete(0, tk.END)
        self.update_button_state()

    def update_button_state(self):
        if self.file_list and self.ffmpeg_path:
            self.convert_btn.config(state=tk.NORMAL)
        else:
            self.convert_btn.config(state=tk.DISABLED)

    def start_convert(self):
        if not self.file_list:
            return
        try:
            target_mb = float(self.target_var.get())
            if target_mb <= 0 or target_mb > 500:
                raise ValueError
        except ValueError:
            messagebox.showerror("エラー", "目標サイズは 1〜500 の数字で入力してください")
            return
        
        self.convert_btn.config(state=tk.DISABLED)
        self.progress.start(10)
        self.status_label.config(text="処理中...", foreground="orange")
        
        thread = threading.Thread(target=self.run_process, args=(target_mb,), daemon=True)
        thread.start()

    def run_process(self, target_mb):
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmpdir = Path(tmpdir)
                
                # 連結
                if len(self.file_list) == 1:
                    combined = Path(self.file_list[0])
                else:
                    self.root.after(0, lambda: self.status_label.config(text="動画を連結中...", foreground="orange"))
                    list_file = tmpdir / "filelist.txt"
                    with open(list_file, "w", encoding="utf-8") as f:
                        for fp in self.file_list:
                            f.write(f"file '{Path(fp).as_posix()}'\n")
                    
                    combined = tmpdir / "combined.mp4"
                    cmd_concat = [
                        self.ffmpeg_path, "-y", "-f", "concat", "-safe", "0",
                        "-i", str(list_file), "-c", "copy", str(combined)
                    ]
                    result = subprocess.run(cmd_concat, capture_output=True, text=True, encoding="utf-8", errors="replace")
                    if result.returncode != 0:
                        raise Exception("連結に失敗しました")
                
                # タイムスタンプ修正
                self.root.after(0, lambda: self.status_label.config(text="タイムスタンプ修正中...", foreground="orange"))
                fixed = tmpdir / "fixed.mp4"
                cmd_fix = [
                    self.ffmpeg_path, "-y", "-i", str(combined),
                    "-map", "0", "-c", "copy",
                    "-fflags", "+genpts",
                    "-avoid_negative_ts", "make_zero",
                    "-movflags", "+faststart",
                    str(fixed)
                ]
                result = subprocess.run(cmd_fix, capture_output=True, text=True, encoding="utf-8", errors="replace")
                if result.returncode != 0:
                    raise Exception("タイムスタンプ修正に失敗しました")
                
                fixed_size = fixed.stat().st_size / (1024 * 1024)
                
                # 出力先
                first_file = Path(self.file_list[0])
                output_file = first_file.parent / f"{first_file.stem}_combined_fixed.mp4"
                
                if fixed_size <= target_mb:
                    # コピーして終了
                    import shutil
                    shutil.copy2(fixed, output_file)
                    self.root.after(0, lambda: self.on_success(output_file, fixed_size, False))
                    return
                
                # 圧縮
                self.root.after(0, lambda: self.status_label.config(text=f"圧縮中... ({fixed_size:.1f}MB → {target_mb}MB)", foreground="orange"))
                duration = get_duration(self.ffmpeg_path, fixed) or 60
                target_bits = target_mb * 1024 * 1024 * 8 * 0.90
                video_bitrate = int(target_bits / duration * 0.85)
                
                cmd_compress = [
                    self.ffmpeg_path, "-y", "-i", str(fixed),
                    "-map", "0",
                    "-c:v", "libx264", "-preset", "medium",
                    "-b:v", str(video_bitrate),
                    "-maxrate", str(int(video_bitrate * 1.2)),
                    "-bufsize", str(int(video_bitrate * 2)),
                    "-c:a", "aac", "-b:a", "128k",
                    "-fflags", "+genpts",
                    "-avoid_negative_ts", "make_zero",
                    "-movflags", "+faststart",
                    "-pix_fmt", "yuv420p",
                    str(output_file)
                ]
                result = subprocess.run(cmd_compress, capture_output=True, text=True, encoding="utf-8", errors="replace")
                if result.returncode != 0:
                    raise Exception("圧縮に失敗しました")
                
                final_size = output_file.stat().st_size / (1024 * 1024)
                self.root.after(0, lambda: self.on_success(output_file, final_size, True))
                
        except Exception as e:
            self.root.after(0, lambda: self.on_error(str(e)))

    def on_success(self, output_file, size_mb, compressed):
        self.progress.stop()
        mode = "連結+圧縮済み" if compressed else "連結+修正のみ"
        self.status_label.config(text=f"完了！ ({mode})", foreground="green")
        self.convert_btn.config(state=tk.NORMAL)
        messagebox.showinfo(
            "完了",
            f"処理が完了しました！\n\n出力:\n{output_file}\nサイズ: {size_mb:.1f} MB\n処理: {mode}"
        )

    def on_error(self, msg):
        self.progress.stop()
        self.status_label.config(text="エラーが発生しました", foreground="red")
        self.convert_btn.config(state=tk.NORMAL)
        messagebox.showerror("エラー", f"処理に失敗しました。\n\n{msg}")

if __name__ == "__main__":
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = ClusterFixApp(root)
    root.mainloop()
