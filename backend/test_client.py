from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    # login as employee_1
    print('Login as employee_1')
    r_login = client.post('/login', json={'username':'employee_1','password':'password'})
    print('login', r_login.status_code)
    token = None
    try:
        token = r_login.json().get('access_token')
    except Exception:
        pass

    headers = {'Authorization': 'Bearer ' + token} if token else {}

    print('POST 1: KB-resolvable (password)')
    r1 = client.post('/chat', json={'message': 'How do I reset my password?'}, headers=headers)
    print(r1.status_code)
    try:
        print(r1.json())
    except Exception:
        print('No JSON response')

    print('\nPOST 2: Non-resolvable (creates ticket)')
    r2 = client.post('/chat', json={'message': 'My laptop is smoking and shuts down'}, headers=headers)
    print(r2.status_code)
    try:
        print(r2.json())
    except Exception:
        print('No JSON response')

    print('\nGET /tickets')
    r3 = client.get('/tickets', headers=headers)
    print(r3.status_code)
    try:
        tickets = r3.json()
        print(tickets)
    except Exception:
        print('No JSON response')

    # pick a ticket created and simulate agent chat
    if tickets:
        t = tickets[-1]
        tid = t['id']
        print(f'\nPOST agent message to ticket {tid}')
        # login as agent
        r_agent = client.post('/login', json={'username':'agent_john','password':'password'})
        agent_token = r_agent.json().get('access_token')
        agent_headers = {'Authorization': 'Bearer ' + agent_token}
        r4 = client.post(f'/tickets/{tid}/messages', json={'message':'We are investigating. Please try restarting.'}, headers=agent_headers)
        print(r4.status_code)
        try:
            print(r4.json())
        except Exception:
            print('No JSON response')

        print(f'\nGET messages for ticket {tid}')
        r5 = client.get(f'/tickets/{tid}/messages', headers=agent_headers)
        print(r5.status_code)
        try:
            print(r5.json())
        except Exception:
            print('No JSON response')

        print(f'\nPATCH ticket {tid} -> resolved')
        r6 = client.patch(f'/tickets/{tid}', json={'status':'resolved'}, headers=agent_headers)
        print(r6.status_code)
        try:
            print(r6.json())
        except Exception:
            print('No JSON response')

if __name__ == '__main__':
    run_tests()
