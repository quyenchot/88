import tkinter as tk
import tkinter.messagebox as messagebox
import pyautogui
import time
import threading
import keyboard  # Thư viện để bắt phím ESC toàn cục

class AutoBruteForceTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Tool Dò Số Pro - Có Phím Dừng Khẩn Cấp ESC")
        self.root.geometry("420x560")
        self.root.attributes("-topmost", True)  # Luôn nổi lên trên cùng

        self.is_running = False
        self.pos_input = None
        self.pos_send = None
        self.pos_ok = None

        # --- KHUNG CẤU HÌNH SỐ ---
        frame_config = tk.LabelFrame(root, text=" 1. Cấu hình đầu số & số bắt đầu ", font=("Arial", 10, "bold"))
        frame_config.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_config, text="Tiền tố (Prefix):", font=("Arial", 9)).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_prefix = tk.Entry(frame_config, font=("Arial", 10), width=18)
        self.entry_prefix.insert(0, "98310")  # Mặc định đầu số ông muốn
        self.entry_prefix.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_config, text="Chạy từ số (0 - 9999):", font=("Arial", 9)).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.entry_start = tk.Entry(frame_config, font=("Arial", 10), width=18)
        self.entry_start.insert(0, "0")  # Bắt đầu từ 0000 hoặc tùy ý đổi
        self.entry_start.grid(row=1, column=1, padx=5, pady=5)

        # --- KHUNG LƯU TỌA ĐỘ ---
        frame_pos = tk.LabelFrame(root, text=" 2. Lưu tọa độ (Click nút -> Chờ 3s -> Rê chuột) ", font=("Arial", 10, "bold"))
        frame_pos.pack(fill="x", padx=10, pady=5)

        self.btn_get_input = tk.Button(frame_pos, text="Lưu Ô Nhập SĐT", command=lambda: self.capture_pos('input'), bg="#ffeb3b", width=38)
        self.btn_get_input.pack(pady=2)
        self.lbl_input = tk.Label(frame_pos, text="Chưa lưu", fg="gray", font=("Arial", 8))
        self.lbl_input.pack()

        self.btn_get_send = tk.Button(frame_pos, text="Lưu Nút Gửi", command=lambda: self.capture_pos('send'), bg="#ffeb3b", width=38)
        self.btn_get_send.pack(pady=2)
        self.lbl_send = tk.Label(frame_pos, text="Chưa lưu", fg="gray", font=("Arial", 8))
        self.lbl_send.pack()

        self.btn_get_ok = tk.Button(frame_pos, text="Lưu Nút OK (Tắt thông báo lỗi)", command=lambda: self.capture_pos('ok'), bg="#ffeb3b", width=38)
        self.btn_get_ok.pack(pady=2)
        self.lbl_ok = tk.Label(frame_pos, text="Chưa lưu (Không bắt buộc)", fg="gray", font=("Arial", 8))
        self.lbl_ok.pack()

        # --- TRẠNG THÁI & NÚT CHẠY ---
        self.lbl_status = tk.Label(root, text="Sẵn sàng! Bấm phím ESC để dừng khẩn cấp bất cứ lúc nào.", font=("Arial", 9, "bold"), fg="blue")
        self.lbl_status.pack(pady=5)

        self.btn_start = tk.Button(root, text="BẮT ĐẦU CHẠY (Dừng bằng phím ESC)", command=self.toggle_run, bg="#4CAF50", fg="white", font=("Arial", 11, "bold"), width=36, height=2)
        self.btn_start.pack(pady=5)

        # Lắng nghe phím ESC toàn cục trên bàn phím
        keyboard.add_hotkey('esc', self.force_stop)

    def capture_pos(self, target_type):
        self.lbl_status.config(text="Đưa chuột vào vị trí và giữ yên...", fg="orange")
        self.root.update()
        for i in range(3, 0, -1):
            self.lbl_status.config(text=f"Lưu sau {i} giây...", fg="orange")
            self.root.update()
            time.sleep(1)
            
        x, y = pyautogui.position()
        if target_type == 'input':
            self.pos_input = (x, y)
            self.lbl_input.config(text=f"Đã lưu: X={x}, Y={y}", fg="green")
        elif target_type == 'send':
            self.pos_send = (x, y)
            self.lbl_send.config(text=f"Đã lưu: X={x}, Y={y}", fg="green")
        elif target_type == 'ok':
            self.pos_ok = (x, y)
            self.lbl_ok.config(text=f"Đã lưu: X={x}, Y={y}", fg="green")
        
        self.lbl_status.config(text="Đã lưu vị trí thành công!", fg="blue")

    def force_stop(self):
        if self.is_running:
            self.is_running = False
            self.btn_start.config(text="BẮT ĐẦU CHẠY (Dừng bằng phím ESC)", bg="#4CAF50")
            self.lbl_status.config(text="ĐÃ DỪNG KHẨN CẤP (Do bạn bấm phím ESC)!", fg="red")

    def toggle_run(self):
        if not self.pos_input or not self.pos_send:
            messagebox.showerror("Thiếu tọa độ", "Ông phải lưu vị trí Ô Nhập SĐT và Nút Gửi trước!")
            return
        
        if not self.is_running:
            self.is_running = True
            self.btn_start.config(text="ĐANG CHẠY... (BẤM ESC ĐỂ DỪNG)", bg="red")
            threading.Thread(target=self.run_loop, daemon=True).start()
        else:
            self.force_stop()

    def run_loop(self):
        try:
            prefix = self.entry_prefix.get().strip()
            start_val = int(self.entry_start.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi", "Tiền tố hoặc số bắt đầu phải là số hợp lệ!")
            self.is_running = False
            self.btn_start.config(text="BẮT ĐẦU CHẠY (Dừng bằng phím ESC)", bg="#4CAF50")
            return

        current_index = start_val
        while self.is_running and current_index <= 9999:
            suffix = f"{current_index:04d}"
            full_num = prefix + suffix
            self.lbl_status.config(text=f"Đang dò: {full_num} (Nhấn ESC để dừng)", fg="blue")
            
            # 1. Click ô SĐT, xóa trắng, gõ số mới
            pyautogui.click(self.pos_input[0], self.pos_input[1])
            time.sleep(0.05)
            pyautogui.hotkey('ctrl', 'a')
            pyautogui.press('backspace')
            pyautogui.write(full_num, interval=0.01)
            time.sleep(0.05)
            
            # 2. Click nút Gửi
            pyautogui.click(self.pos_send[0], self.pos_send[1])
            time.sleep(0.6)  # Thời gian chờ web phản hồi (có thể tăng lên nếu mạng lag)
            
            # 3. Click nút OK thông báo lỗi (nếu có lưu)
            if self.pos_ok:
                pyautogui.click(self.pos_ok[0], self.pos_ok[1])
                time.sleep(0.15)
            
            current_index += 1
        
        self.is_running = False
        self.btn_start.config(text="BẮT ĐẦU CHẠY (Dừng bằng phím ESC)", bg="#4CAF50")
        self.lbl_status.config(text="Đã chạy xong hoặc dừng!", fg="green")

if __name__ == "__main__":
    root = tk.Tk()
    app = AutoBruteForceTool(root)
    root.mainloop()