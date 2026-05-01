import socket

print('Resolving hostname...')
try:
    ip = socket.gethostbyname('db.qkizotknzoqyrivvqoyz.supabase.co')
    print(f'IP address: {ip}')
except Exception as e:
    print(f'Error: {e}')
