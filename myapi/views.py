from django.utils.dateparse import parse_datetime
from rest_framework.authentication import get_authorization_header
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import APIException, AuthenticationFailed
from .authentification import decode_refresh_token, is_authenticated, delete_access_token, \
    generated_access_refresh_token, decode_access_token
from .serializers import UserSerializer, UserGroupSerializer, ServeurSerializer, AppSerializer, MetricsSerializer, \
    UpdateUserSerializer
from .models import User, JwtTable, UserGroup, AppTable, ServeurTable, Metrics



class RegisterAPIView(APIView):
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class LoginAPIView(APIView):
    def post(self, request):
        user = User.objects.filter(email=request.data['email']).first()

        if not user:
            raise APIException('Invalid credentials 1!')

        if not user.check_password(request.data['password']):
            raise APIException('Invalid credentials 2!')

        return generated_access_refresh_token(user.id, user.username, user.name, user.email, user.contact,
                                              user.date_joined)


class UserAPIView(APIView):
    serializer_class = UserSerializer

    def get(self, request):
        if is_authenticated(request):
            user_list = User.objects.all()

            return Response(UserSerializer(user_list, many=True).data)

        raise AuthenticationFailed('unauthenticated')


class UpdateUserAPIView(APIView):
    serializer_class = UpdateUserSerializer

    def put(self, request):
        print("Authentification de l'utilisateur en cours ...............")
        if is_authenticated(request):
            auth = get_authorization_header(request).split()
            print(auth)
            if auth and len(auth) == 2:
                token = auth[1].decode('utf-8')
                id_user = decode_access_token(token)
                print(id_user)
                user = User.objects.filter(id=id_user).first()
                print(user)
                serializer = UpdateUserSerializer(user, data=request.data, partial=True)

                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data)
                return Response(serializer.errors)
            return Response(data='{erreur de token}')

        raise AuthenticationFailed('unauthenticated')


class UserGroupAPIView(APIView):
    serializer_class = UserGroupSerializer

    def get(self, request):
        if is_authenticated(request):
            group_list = UserGroup.objects.all()

            return Response(UserSerializer(group_list, many=True).data)

        raise AuthenticationFailed('unauthenticated')


class RefreshAPIView(APIView):
    def post(self, request):
        refresh_token = request.data.get('refreshtoken')
        refresh = JwtTable.objects.filter(refresh_token=refresh_token)
        if len(refresh) == 0:
            print(refresh_token)
            raise AuthenticationFailed('unauthenticated')
        id = decode_refresh_token(refresh_token)
        user = User.objects.filter(id=id).first()
        refresh[0].delete()
        return generated_access_refresh_token(user.id, user.username, user.name, user.email, user.contact,
                                              user.date_joined)


class LogoutAPIView(APIView):
    def post(self, request):
        response = Response()
        auth = get_authorization_header(request).split()
        if auth and len(auth) == 2:
            token = auth[1].decode('utf-8')
            delete_access_token(token)
            response.data = {
                'message': 'success'
            }
        return response


class VerifUserAPIView(APIView):
    def post(self, request):
        authenticated = is_authenticated(request)
        response = Response()

        response.data = {
            'message': authenticated
        }
        return response


class ServeurListAPIView(APIView):
    def get(self, request):
        if is_authenticated(request):
            serveur_list = ServeurTable.objects.all()

            return Response(ServeurSerializer(serveur_list, many=True).data)

        raise AuthenticationFailed('unauthenticated')


class AppListAPIView(APIView):
    def get(self, request):
        if is_authenticated(request):
            app_list = AppTable.objects.all()

            return Response(AppSerializer(app_list, many=True).data)

        raise AuthenticationFailed('unauthenticated')

    def post(self, request):
        if is_authenticated(request):
            serializer = AppSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            return Response(serializer.data)

        raise AuthenticationFailed('unauthenticated')


class RegisterMetricAPIView(APIView):
    def post(self, request):
        if is_authenticated(request):
            serializer = MetricsSerializer(data=request.data, many=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            return Response(serializer.data)

        raise AuthenticationFailed('unauthenticated')


class MetricsServerAPIView(APIView):
    def post(self, request):
        if is_authenticated(request):
            id_serv = request.data.get('IdServeur')
            if id_serv is None or not isinstance(id_serv, int):
                return Response('Bad parameter. Parameter must be an integer and not null.')

            queryset = Metrics.objects.filter(type='serveur', serveur=id_serv)
            if not queryset.exists():
                return Response({"detail": "No metrics found for the specified server."})

            latest_date_joined = queryset.order_by('-date_joined').values_list('date_joined', flat=True).first()
            if latest_date_joined is None:
                return Response({"detail": "No metrics found for the specified server."})

            latest_datetime = parse_datetime(str(latest_date_joined))
            latest_date = latest_datetime.date()
            latest_hour = latest_datetime.hour
            latest_minute = latest_datetime.minute

            list_metrics = queryset.filter(date_joined__date=latest_date, date_joined__hour=latest_hour,
                                           date_joined__minute=latest_minute)

            return Response(MetricsSerializer(list_metrics, many=True).data)

        raise AuthenticationFailed('unauthenticated')


class MetricsAppAPIView(APIView):
    def post(self, request):
        if is_authenticated(request):
            id_app = request.data.get('IdApplication')
            if id_app is None or not isinstance(id_app, int):
                return Response({'Bad parameter. Parameter must be an integer and not null.'})

            queryset = Metrics.objects.filter(type='application', application=id_app)
            if not queryset.exists():
                return Response({"detail": "No metrics found for the specified application."})

            latest_date_joined = queryset.order_by('-date_joined').values_list('date_joined', flat=True).first()

            latest_datetime = parse_datetime(str(latest_date_joined))
            latest_date = latest_datetime.date()
            latest_hour = latest_datetime.hour
            latest_minute = latest_datetime.minute

            list_metrics = queryset.filter(date_joined__date=latest_date, date_joined__hour=latest_hour, \
                                           date_joined__minute=latest_minute)

            return Response(MetricsSerializer(list_metrics, many=True).data)

        raise AuthenticationFailed('unauthenticated')

# Create your views here.
