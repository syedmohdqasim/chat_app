import unittest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch
import node

class TestNode(unittest.IsolatedAsyncioTestCase):
    async def test_send_message(self):
        """Verify that send_message correctly opens a connection and writes the encoded message."""
        # This test checks if send_message can connect and send data to a mock server
        host = '127.0.0.1'
        port = 8888
        message = "Hello Test"
        
        # Mock open_connection
        mock_reader = AsyncMock()
        # StreamWriter methods: write (sync), drain (async), close (sync), wait_closed (async)
        mock_writer = MagicMock()
        mock_writer.drain = AsyncMock()
        mock_writer.wait_closed = AsyncMock()
        
        with patch('asyncio.open_connection', return_value=(mock_reader, mock_writer)) as mock_open:
            await node.send_message(host, port, message)
            
            # Verify open_connection was called with correct host and port
            mock_open.assert_called_once_with(host, port)
            
            # Verify writer.write was called with the encoded message
            mock_writer.write.assert_called_once_with(message.encode())
            
            # Verify writer.drain and close were called
            mock_writer.drain.assert_called_once()
            mock_writer.close.assert_called_once()
            mock_writer.wait_closed.assert_called_once()

    async def test_handle_incoming(self):
        """Verify that handle_incoming correctly processes an incoming message and prints it."""
        # This test checks if handle_incoming correctly reads from the reader
        mock_reader = AsyncMock()
        mock_writer = MagicMock()
        mock_writer.wait_closed = AsyncMock()
        
        # Simulate receiving one message then closing connection
        mock_reader.read.side_effect = [b"Test Message", b""]
        
        # Mock writer.get_extra_info to return a dummy address (it's a sync method)
        mock_writer.get_extra_info.return_value = ('127.0.0.1', 9999)
        
        with patch('builtins.print') as mock_print:
            await node.handle_incoming(mock_reader, mock_writer)
            
            # Check if received message was printed
            # node.py prints: f"\n[Received from {address}] {message}"
            mock_print.assert_any_call("\n[Received from ('127.0.0.1', 9999)] Test Message")
            
            # Verify connection closure
            mock_writer.close.assert_called_once()
            mock_writer.wait_closed.assert_called_once()

if __name__ == '__main__':
    unittest.main()
