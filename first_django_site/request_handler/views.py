from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

MAX_FILE_LEN = 2*1024 #2 кб

def handler(request: HttpRequest) -> HttpResponse:
    try:
        file = request.FILES['file']
        file_content = file.read()
        if len(file_content) > MAX_FILE_LEN:
            answer = 'File in too large.'
            file_content = ''
        else:
            answer = 'Acceptable file size.'
    except Exception as err:
        file = f'{err} No file.'
        answer = file
        file_content = ''
    return render(request, 'request_handler/handler.html', context = {'answer': answer, 'file': file, 'file_content': file_content})
