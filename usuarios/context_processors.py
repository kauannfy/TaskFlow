def eh_gestor(request):
    user = request.user
    return {
        'eh_gestor': (
            user.is_authenticated
            and user.groups.filter(name='Gestores').exists()
        ),
    }
