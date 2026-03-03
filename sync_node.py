import socket
import threading
import sys

def handle_client(conn, addr):
    """Handles an individual client connection."""
    print(f"\n[Incoming] Connection from {addr}")
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                print(f"[Incoming] Connection closed by {addr}")
                break
            message = data.decode()
            print(f"\n[Received from {addr}] {message}")
            print("> ", end="", flush=True)
    except Exception as e:
        print(f"[Incoming] Error: {e}")
    finally:
        conn.close()

def run_server(port):
    """Listens for incoming connections and spawns a thread for each."""
    try:
        server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind(('127.0.0.1', port))
        server_sock.listen(5)
        print(f"[*] Node listening on ('127.0.0.1', {port})")
        
        while True:
            conn, addr = server_sock.accept()
            client_thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            client_thread.start()
    except Exception as e:
        # Avoid printing error if socket closed on exit
        if not isinstance(e, (KeyboardInterrupt, SystemExit)):
             print(f"[*] Server Error: {e}")
    finally:
        server_sock.close()

def send_message(target_host, target_port, message):
    """Connects to a target and sends a message."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((target_host, target_port))
            s.sendall(message.encode())
            print(f"[Sent to {target_host}:{target_port}] {message}")
    except Exception as e:
        print(f"[Error sending message] {e}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python sync_node.py <listen_port>")
        return
        
    listen_port = int(sys.argv[1])
    
    # Start the server in a separate background thread
    server_thread = threading.Thread(target=run_server, args=(listen_port,), daemon=True)
    server_thread.start()
    
    print("Commands:")
    print("  send <host> <port> <message>")
    print("  quit")
    
    while True:
        print("> ", end="", flush=True)
        line = sys.stdin.readline()
        if not line:
            break
        
        line = line.strip()
        if not line:
            continue
            
        parts = line.split(' ', 3)
        if parts[0] == 'send' and len(parts) >= 4:
            host = parts[1]
            try:
                port = int(parts[2])
                message = parts[3]
                send_message(host, port, message)
            except ValueError:
                print("Port must be an integer.")
        elif parts[0] == 'quit':
            break
        else:
            print("Unknown command or missing arguments.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
