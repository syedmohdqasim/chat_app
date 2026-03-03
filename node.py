import asyncio
import sys

async def handle_incoming(reader, writer):
    address = writer.get_extra_info('peername')
    print(f"\n[Incoming] Connection from {address}")
    try:
        while True:
            data = await reader.read(1024)
            if not data:
                print(f"[Incoming] Connection closed by {address}")
                break
            message = data.decode()
            print(f"\n[Received from {address}] {message}")
            print("> ", end="", flush=True)
    except Exception as e:
        print(f"[Incoming] Error: {e}")
    finally:
        writer.close()
        await writer.wait_closed()

async def run_server(port):
    server = await asyncio.start_server(handle_incoming, '127.0.0.1', port)
    addr = server.sockets[0].getsockname()
    print(f"[*] Node listening on {addr}")
    async with server:
        await server.serve_forever()

async def send_message(target_host, target_port, message):
    try:
        reader, writer = await asyncio.open_connection(target_host, target_port)
        writer.write(message.encode())
        await writer.drain()
        writer.close()
        await writer.wait_closed()
        print(f"[Sent to {target_host}:{target_port}] {message}")
    except Exception as e:
        print(f"[Error sending message] {e}")

async def user_input_loop():
    print("Commands:")
    print("  send <host> <port> <message>")
    print("  quit")
    
    loop = asyncio.get_event_loop()
    while True:
        line = await loop.run_in_executor(None, sys.stdin.readline)
        if not line:
            break
        
        line = line.strip()
        if not line:
            continue
            
        parts = line.split(' ', 3)
        if parts[0] == 'send' and len(parts) >= 4:
            host = parts[1]
            port = int(parts[2])
            message = parts[3]
            await send_message(host, port, message)
        elif parts[0] == 'quit':
            break
        else:
            print("Unknown command or missing arguments.")
        print("> ", end="", flush=True)

async def main():
    if len(sys.argv) < 2:
        print("Usage: python node.py <listen_port>")
        return
        
    listen_port = int(sys.argv[1])
    
    # Run server and input loop concurrently
    server_task = asyncio.create_task(run_server(listen_port))
    input_task = asyncio.create_task(user_input_loop())
    
    print("> ", end="", flush=True)
    
    # Wait for either to finish (usually input_task on 'quit')
    done, pending = await asyncio.wait(
        [server_task, input_task],
        return_when=asyncio.FIRST_COMPLETED
    )
    
    for task in pending:
        task.cancel()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
