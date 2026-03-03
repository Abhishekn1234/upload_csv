import csv
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserSerializer
from .models import User

class UploadCSVView(APIView):

    def post(self, request):
        file = request.FILES.get("file")

        # Accept only CSV files
        if not file or not file.name.endswith(".csv"):
            return Response(
                {"error": "Only .csv files are allowed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        decoded_file = file.read().decode("utf-8").splitlines()
        reader = csv.DictReader(decoded_file)

        records_saved = 0
        records_rejected = 0
        errors = []

        for index, row in enumerate(reader, start=1):
            serializer = UserSerializer(data=row)

            if serializer.is_valid():
                email = serializer.validated_data["email"]

                # Skip duplicate emails
                if User.objects.filter(email=email).exists():
                    records_rejected += 1
                    errors.append({
                        "row": index,
                        "error": "Duplicate email skipped."
                    })
                    continue

                serializer.save()
                records_saved += 1
            else:
                records_rejected += 1
                errors.append({
                    "row": index,
                    "error": serializer.errors
                })

        return Response({
            "records_saved": records_saved,
            "records_rejected": records_rejected,
            "errors": errors
        })
