from rest_framework import serializers

from users.models import User


class UserProfileSerializer(serializers.ModelSerializer):
    referrals = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "phone",
            "invite_code",
            "activated_invite_code",
            "referrals",
        )

    def get_referrals(self, obj):
        users = User.objects.filter(activated_invite_code=obj)
        return [user.phone for user in users]
