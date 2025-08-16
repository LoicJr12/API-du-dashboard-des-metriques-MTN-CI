import datetime
import jwt
from rest_framework import exceptions
from rest_framework.authentication import get_authorization_header
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response

from .models import User, JwtTable


def create_access_token(id):
    return jwt.encode({
        'user_id': id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=360),
        'iat': datetime.datetime.utcnow()
    }, 'access_secret', algorithm='HS256')


def is_authenticated(request):
    try:
        auth = get_authorization_header(request).split()
        if auth and len(auth) == 2:
            token = auth[1].decode('utf-8')

            list_jwt = JwtTable.objects.filter(access_token=token)
            if len(list_jwt) == 0:
                return False
            # verification de l'intégrité du token
            jwt.decode(token, 'access_secret', algorithms='HS256')

            return True

        return False
    except:
        raise exceptions.AuthenticationFailed('unauthenticated')


def delete_access_token(token):
    list_jwt = JwtTable.objects.filter(access_token=token)
    if len(list_jwt) == 0:
        raise AuthenticationFailed('unauthenticated')

    list_jwt[0].delete()


def decode_access_token(token):
    try:
        payload = jwt.decode(token, 'access_secret', algorithms='HS256')
        return payload['user_id']
    except:
        raise exceptions.AuthenticationFailed('unauthenticated')


def create_refresh_token(id):
    return jwt.encode({
        'user_id': id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1),
        'iat': datetime.datetime.utcnow()
    }, 'refresh_secret', algorithm='HS256')


def decode_refresh_token(token):
    try:
        payload = jwt.decode(token, 'refresh_secret', algorithms='HS256')

        return payload['user_id']
    except:
        raise exceptions.AuthenticationFailed('unauthenticated')


def generated_access_refresh_token(id, username, name, email, contact, date):
    access_token = create_access_token(id)
    refresh_token = create_refresh_token(id)

    new_jwt = JwtTable(access_token=access_token, refresh_token=refresh_token)
    new_jwt.save()

    response = Response()

    response.data = {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'name': name,
        'username': username,
        'email': email,
        'contact': contact,
        'date': date
    }

    return response
