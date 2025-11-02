from django.urls import path
from . import views  # 导入视图函数

urlpatterns = [
    # 原始数据表页面路由
    path('original-data/', views.original_data, name='original_data'),
    # PM25时间趋势页面路由
    path('pm25-time-trend/', views.pm25_time_trend, name='pm25_time_trend'),
    # 后续新增页面可在此添加路由
]
