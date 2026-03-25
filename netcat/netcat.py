import subprocess
import shlex
import socket


def execute(cmd):
    cmd = cmd.strip()
    if not cmd:
        return ""

    try:
        output = subprocess.check_output(
            ["powershell", "-Command", cmd],  # ← Chạy qua PowerShell
            stderr=subprocess.STDOUT
        )
        return output.decode("utf-8", errors="replace")
    except subprocess.CalledProcessError as e:
        return e.output.decode("utf-8", errors="replace")
    except Exception as e:
        return str(e)


class NetCat:
    def __init__(self, args, buffer=None):
        self.args = args
        self.buffer = buffer
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def run(self):
        """Điểm vào chính: listen nếu là server, send nếu là client."""
        if self.args.listen:
            self.listen()
        else:
            self.send()

    def send(self):
        """Kết nối tới target và gửi/nhận dữ liệu tương tác."""
        self.socket.connect((self.args.target, self.args.port))

        # Gửi buffer ban đầu nếu có (ví dụ: stdin piped vào)
        if self.buffer:
            self.socket.send(self.buffer)

        try:
            while True:
                recv_len = 1
                response = b""
                while recv_len:
                    data = self.socket.recv(4096)
                    recv_len = len(data)
                    response += data
                    if recv_len < 4096:
                        break

                if response:
                    print(response.decode("utf-8", errors="replace"), end="")

                # Đọc lệnh từ người dùng và gửi tới server
                buffer = input("") + "\n"
                self.socket.send(buffer.encode())

        except KeyboardInterrupt:
            print("\n[*] Người dùng ngắt kết nối.")
        finally:
            self.socket.close()

    def listen(self):
        """Bind và lắng nghe kết nối đến (chế độ server/listener)."""
        self.socket.bind((self.args.target, self.args.port))
        self.socket.listen(5)
        print(f"[*] Listening on {self.args.target}:{self.args.port}")

        try:
            while True:
                client_socket, addr = self.socket.accept()
                print(f"[*] Kết nối từ {addr[0]}:{addr[1]}")
                self.handle(client_socket)
        except KeyboardInterrupt:
            print("\n[*] Server dừng.")
        finally:
            self.socket.close()

    def handle(self, client_socket):
        """Xử lý kết nối: nhận lệnh từ client, thực thi, trả kết quả."""
        try:
            # Gửi prompt ban đầu
            client_socket.send(b"<netcat:#> ")

            while True:
                # Nhận lệnh từ client
                cmd_buffer = b""
                while b"\n" not in cmd_buffer:
                    chunk = client_socket.recv(1024)
                    if not chunk:
                        return
                    cmd_buffer += chunk

                cmd = cmd_buffer.decode("utf-8", errors="replace").strip()

                # Lệnh thoát
                if cmd.lower() in ("exit", "quit"):
                    client_socket.send(b"[*] Bye!\n")
                    break

                # Thực thi lệnh và gửi output về
                output = execute(cmd)
                if not output:
                    output = "(no output)\n"
                response = output + "\n<netcat:#> "
                client_socket.send(response.encode("utf-8"))

        except ConnectionResetError:
            print("[!] Client ngắt kết nối.")
        except Exception as e:
            print(f"[!] Lỗi: {e}")
        finally:
            client_socket.close()






