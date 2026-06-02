from rest_framework import serializers
from .models import User, Student, Notification, Badge, StudentBadge, Score, Quiz


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['niveau', 'pointsTotal']


class UserSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'nom', 'prenom', 'role',
            'email', 'phone',
            'photo_profil', 'facebook', 'instagram',
            'student'
        ]
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    # Houni n-ziydou el fields elli n-hebbo n-handlingohom manualy
    email = serializers.EmailField(required=True)
    prenom = serializers.CharField(required=True)
    nom = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ['nom', 'prenom', 'email', 'password', 'role']

    def create(self, validated_data):

        email = validated_data.pop('email')
        prenom = validated_data.pop('prenom')
        nom = validated_data.pop('nom')
        password = validated_data.pop('password')
        role = validated_data.get('role', 'STUDENT')

        user = User.objects.create_user(
            email=email,
            password=password,
            nom=nom,
            prenom=prenom,
            role=role
        )



        if role == 'STUDENT':
            Student.objects.create(id=user, niveau=1, pointsTotal=0)

        return user


class NotificationSerializer(serializers.ModelSerializer):
    time = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ['id', 'message', 'type', 'lu', 'time']

    def get_time(self, obj):
        from django.utils import timezone
        diff = timezone.now() - obj.date
        total = int(diff.total_seconds())
        if total < 60:
            return "just now"
        elif total < 3600:
            return f"{total // 60} min ago"
        elif total < 86400:
            return f"{total // 3600} hour ago"
        else:
            return f"{diff.days} day ago"


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ['id', 'nom', 'description', 'conditionPoints']


class StudentBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = StudentBadge
        fields = ['id', 'badge', 'dateObtention']

class QuizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ['id', 'titre']


class ScoreSerializer(serializers.ModelSerializer):
    quiz = QuizSerializer(read_only=True)
    time = serializers.SerializerMethodField()

    class Meta:
        model = Score
        fields = ['id', 'valeur', 'quiz', 'time']

    def get_time(self, obj):
        from django.utils import timezone
        diff = timezone.now() - obj.date
        total = int(diff.total_seconds())
        if total < 60:
            return "just now"
        elif total < 3600:
            return f"{total // 60} min ago"
        elif total < 86400:
            return f"{total // 3600} hour ago"
        else:
            return f"{diff.days} day ago"