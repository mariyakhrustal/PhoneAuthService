from rest_framework import serializers

from users.models import User


class UserProfileSerializer(serializers.ModelSerializer):
    activated_invite_code = serializers.SlugRelatedField(read_only=True, slug_field="invite_code")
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
        return [user.phone for user in obj.referrals.all()]
