from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0002_user_holiday_balance_user_incentive'),
    ]
    run_before = [
        ('account', '0001_initial'),
    ]
    operations = []