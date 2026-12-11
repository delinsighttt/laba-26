# Шаг 1. Соберите клиента с двумя режимами
import os
import json
import requests

REAL = os.getenv('REAL_LLM') == '1'
MODEL = os.getenv('OLLAMA_MODEL', 'qwen2.5:0.5b')
def ask(messages, temperature=0.2):
    payload = {'model': MODEL, 'messages': messages,
               'stream': False,
               'options': {'temperature': temperature, 'top_p': 0.9}}
    if not REAL:
        return {'message': {'content': '[ИМИТАЦИЯ] ' +
                    messages[-1]['content']}, 'mode': 'mock'}
    response = requests.post('http://127.0.0.1:11434/api/chat',
                             json=payload, timeout=90)
    response.raise_for_status()
    return response.json()

# Шаг 2. Сохраните историю
history = [{'role':'system','content':'Отвечай кратко.'}]
for question in ['Как сохранить игру?', 'А как загрузить её?']:
    history.append({'role':'user','content':question})
    try:
        data = ask(history)
        answer = data['message']['content']
        print(answer)
        history.append({'role':'assistant','content':answer})
    except (requests.RequestException, KeyError, ValueError) as e:
        history.pop()
        print('Ошибка API:', type(e).__name__)
        break
with open('dialog.json','w',encoding='utf-8') as f:
    json.dump({'mode':'real' if REAL else 'mock',
               'messages':history}, f, ensure_ascii=False, indent=2)
print('Сообщений:',len(history))

# Шаг 3. Проверьте параметры и формат
question = [{'role':'user','content':'Назови два способа учить Python.'}]
for temp in [0.2, 0.8]:
    try:
        data = ask(question, temp)
        print('temperature',temp, data['message']['content'])
    except (requests.RequestException, KeyError, ValueError):
        print('Нет корректного ответа сервера')
        break
