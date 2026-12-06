from django.contrib import messages
from django.shortcuts import redirect, render

from . import forms


def cadastrar_usuario(request):
    if request.method == 'POST':
        form = forms.UsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Conta criada com sucesso! Faça login.')
            return redirect('login')
    else:
        form = forms.UsuarioForm()

    return render(request, 'usuarios/cadastro.html', {'form': form})