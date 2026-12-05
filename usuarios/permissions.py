from django.core.exceptions import PermissionDenied


def usuario_gestor(user):
    if user.groups.filter(name='Gestores').exists():
        return True
    raise PermissionDenied
