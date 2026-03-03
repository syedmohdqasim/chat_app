import asyncio

async def handle_client(reader, writer):
    address = writer.get_extra_info('peername')
    print(f"Accepted connection from {address}")

    try:
        while True:
            data = await reader.read(100)
            if not data:
                print(f"Connection closed by {address}")
                break

            message = data.decode()
            print(f"Received {message!r} from {address}")

            response = f"Ack: {message}"
            print(f"Sending {response!r} to {address}")
            writer.write(response.encode())
            await writer.drain()
    except asyncio.CancelledError:
        pass
    finally:
        writer.close()
        await writer.wait_closed()

async def main():
    server = await asyncio.start_server(handle_client, '127.0.0.1', 8888)
    addr = server.sockets[0].getsockname()
    print(f'Transmitter (Server) serving on {addr}')

    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main())
