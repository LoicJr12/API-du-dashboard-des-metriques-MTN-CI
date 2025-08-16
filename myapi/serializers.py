from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from .models import User, UserGroup, AppTable, ServeurTable, Metrics


class UserSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'username', 'email', 'password', 'contact', 'date_joined']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        instance = self.Meta.model(**validated_data)
        if password is not None:
            instance.set_password(password)
        instance.save()
        return instance


class UpdateUserSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'username', 'email', 'password', 'contact']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def update(self, instance,validated_data):
        password = validated_data.pop('password', None)
        if password is not None:
            instance.set_password(password)
        instance.save()
        return instance





class UserGroupSerializer(ModelSerializer):
    class Meta:
        model = UserGroup
        fields = ['id', 'name']


class ServeurSerializer(ModelSerializer):
    class Meta:
        model = ServeurTable
        fields = ['id', 'name', 'adresse_ip', 'description']


class AppSerializer(ModelSerializer):
    class Meta:
        model = AppTable
        fields = ['id', 'name', 'version', 'type', 'lien', 'serveur_id', 'description']


class MetricsListSerializer(serializers.ListSerializer):
    def create(self, validated_data):
        metrics_instances = [Metrics(**item) for item in validated_data]
        return Metrics.objects.bulk_create(metrics_instances)


class MetricsSerializer(ModelSerializer):
    class Meta:
        model = Metrics
        fields = ['id', 'name', 'value', 'type', 'serveur', 'application', 'date_joined', 'description']
        list_serializer_class = MetricsListSerializer

    def validate(self, data):
        errors = {}
        type_field = data.get('type')
        app_field = data.get('application')
        serv_field = data.get('serveur')

        if type_field == "serveur" and app_field:
            raise serializers.ValidationError("Cannot have application field set when type is 'serveur'.")

        if type_field == "serveur" and not serv_field:
            raise serializers.ValidationError("Cannot have serveur field null when type is 'serveur'.")

        if type_field == "application" and serv_field:
            raise serializers.ValidationError("Cannot have server field set when type is 'application'.")

        if type_field == "application" and not app_field:
            raise serializers.ValidationError("Cannot have application field null when type is 'application'.")

        if 'name' not in data or not data['name']:
            errors['name'] = 'Name field is required.'

        if 'value' not in data or not data['value']:
            errors['value'] = 'Value field is required.'

        if 'type' not in data or not data['type']:
            errors['type'] = 'Type field is required.'

        if 'description' not in data or not data['description']:
            errors['description'] = 'Description field is required.'

        if errors:
            raise serializers.ValidationError(errors)

        return data

#def create(self, validated_data):
#    instance = Metrics.objects.create(**validated_data)
#    instance.save()
#    return instance
