from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from datetime import date
from rest_framework import serializers

User = get_user_model()


class SignupSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['full_name', 'email', 'password', 'date_of_birth', 'profile_pic']
        extra_kwargs = {
            'password': {'write_only': True, 'min_length': 6}
        }

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('Email already in use')
        return value

    def validate_date_of_birth(self, value):
        if value and value > date.today():
            raise serializers.ValidationError('Date of birth cannot be in the future')
        return value

    def validate_profile_pic(self, value):
        if value is None:
            return value
        # Limit: 2 MB and must be an image
        max_bytes = 2 * 1024 * 1024
        size = getattr(value, 'size', 0)
        content_type = getattr(value, 'content_type', '') or ''
        if size and size > max_bytes:
            raise serializers.ValidationError('Profile picture must be 2 MB or less')
        if 'image' not in content_type.lower():
            raise serializers.ValidationError('Invalid file type. Please upload an image')
        return value

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return User.objects.create(**validated_data)


class ProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(read_only=True)

    class Meta:
        model = User
        fields = ['full_name', 'email', 'date_of_birth', 'profile_pic']
