from django.urls import path

from .views import (
    HomeAPIView,
    PredictAPIView,
    ReportAPIView
)


urlpatterns = [

    path(
        "",
        HomeAPIView.as_view(),
        name="home"
    ),

    path(
        "predict/",
        PredictAPIView.as_view(),
        name="predict"
    ),
    path(
            "report/",
            ReportAPIView.as_view(),
            name="report"
        ),
]