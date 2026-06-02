import jwt
import datetime
from django.conf import settings
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
import os
from django.conf import settings as django_settings
from .models import User, Student, Notification, Badge, StudentBadge, Score, Quiz
from .serializers import (
    UserSerializer, RegisterSerializer,
    NotificationSerializer, BadgeSerializer, StudentBadgeSerializer,
    ScoreSerializer, QuizSerializer
)


def create_notification(user, message, notif_type='info'):
    try:
        Notification.objects.create(
            users=user,
            message=message,
            type=notif_type,
            lu=False
        )
    except Exception as e:
        print(f"ERREUR notification : {e}")


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        identifier = request.data.get('identifier')
        password = request.data.get('password')

        if not identifier or not password:
            return Response({'error': 'Identifiant et mot de passe requis'}, status=status.HTTP_400_BAD_REQUEST)

        user = None
        if '@' in identifier:
            user = User.objects.filter(email=identifier).first()
        elif identifier.replace('+', '').replace(' ', '').isdigit():
            user = User.objects.filter(phone=identifier).first()
        else:
            user = User.objects.filter(nom=identifier).first()


        if not user:
            return Response({'error': 'Utilisateur introuvable'}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.check_password(password):
            return Response({'error': 'Mot de passe incorrect'}, status=status.HTTP_401_UNAUTHORIZED)

        token = jwt.encode({
            'user_id': user.id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1)
        }, settings.SECRET_KEY, algorithm='HS256')

        return Response({
            'access': token,
            'nom': user.nom,
            'prenom': user.prenom
        })


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # 1. Genere el token lel user jdid
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'access': str(refresh.access_token),
                'nom': user.nom,
                'prenom': user.prenom,
                'message': 'Compte créé avec succès !'
            }, status=status.HTTP_201_CREATED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def put(self, request):
        user = request.user
        fields = ['nom', 'prenom', 'email', 'phone', 'facebook', 'instagram']
        field_labels = {
            'nom': 'Nom', 'prenom': 'Prenom', 'email': 'Email',
            'phone': 'Telephone', 'facebook': 'Facebook', 'instagram': 'Instagram'
        }
        changes = []

        for field in fields:
            value = request.data.get(field)
            if value is not None and value != '':
                old_value = getattr(user, field, None) or ''
                if str(value) != str(old_value):
                    changes.append(f"{field_labels[field]}: '{old_value}' -> '{value}'")
                    setattr(user, field, value)

        user.save()

        if changes:
            create_notification(user, f"Profil modifie : {' | '.join(changes)}", 'profile')

        return Response(UserSerializer(user).data)


class UploadPhotoView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        user = request.user
        photo = request.FILES.get('photo')

        if not photo:
            return Response({'error': 'Aucune photo envoyee'}, status=status.HTTP_400_BAD_REQUEST)

        upload_dir = os.path.join(django_settings.MEDIA_ROOT, 'profiles')
        os.makedirs(upload_dir, exist_ok=True)
        filename = f"user_{user.id}_{photo.name}"
        filepath = os.path.join(upload_dir, filename)

        with open(filepath, 'wb+') as f:
            for chunk in photo.chunks():
                f.write(chunk)

        user.photo_profil = f"/media/profiles/{filename}"
        user.save()

        create_notification(user, "Photo de profil mise à jour", 'photo')

        return Response({'message': 'Photo mise a jour', 'photo_profil': user.photo_profil})


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        user = request.user
        current = request.data.get('current_password')
        new = request.data.get('new_password')

        if not user.check_password(current):
            return Response({'error': 'Mot de passe actuel incorrect'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new)
        user.save()

        create_notification(user, "Mot de passe modifie avec succes", 'security')

        return Response({'message': 'Mot de passe mis a jour'})


class NotificationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifs = Notification.objects.filter(users=request.user)
        return Response(NotificationSerializer(notifs, many=True).data)

    def put(self, request):
        Notification.objects.filter(users=request.user).update(lu=True)
        return Response({'message': 'Notifications marquees comme lues'})


class BadgesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            student = Student.objects.get(id=request.user)
            student_badges = StudentBadge.objects.filter(student=student).select_related('badge')
            return Response(StudentBadgeSerializer(student_badges, many=True).data)
        except Student.DoesNotExist:
            return Response([])


class UserListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(UserSerializer(User.objects.all(), many=True).data)


class RecentActivityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            student = Student.objects.get(id=request.user)
            scores = Score.objects.filter(student=student).select_related('quiz')[:5]
            return Response(ScoreSerializer(scores, many=True).data)
        except Student.DoesNotExist:
            return Response([])

class FavoriteCategoriesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            student = Student.objects.get(id=request.user)
            scores = Score.objects.filter(student=student).select_related('quiz__category')

            categories = {}
            for score in scores:
                if not score.quiz or not score.quiz.category:
                    continue
                cat_id = score.quiz.category.id
                cat_nom = score.quiz.category.nom or 'Autre'

                if cat_id not in categories:
                    categories[cat_id] = {
                        'category': cat_nom,
                        'count': 0,
                        'total': 0,
                        'best': 0
                    }
                categories[cat_id]['count'] += 1
                categories[cat_id]['total'] += score.valeur or 0
                categories[cat_id]['best'] = max(
                    categories[cat_id]['best'], score.valeur or 0
                )

            result = []
            for data in categories.values():
                result.append({
                    'category': data['category'],
                    'count': data['count'],
                    'avg': round(data['total'] / data['count']),
                    'best': data['best'],
                })

            result.sort(key=lambda x: (x['best'], x['avg']), reverse=True)
            return Response(result[:3])

        except Student.DoesNotExist:
            return Response([])