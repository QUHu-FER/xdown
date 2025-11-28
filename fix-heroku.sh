#!/bin/bash

# Heroku Deployment Fix Script
echo "🔧 Fixing Heroku Deployment Issues..."

# Set environment variables (ganti YOUR_APP_NAME dengan nama app Heroku Anda)
APP_NAME="xdown-c18d728dff3b"

echo "📝 Setting environment variables..."
heroku config:set BOT_TOKEN="7864101461:AAGC5dvUyQ_AUIRg8RVGJaXbgOO8m96Cc9Y" -a $APP_NAME
heroku config:set ADMIN_USERNAME="Quhufs" -a $APP_NAME  
heroku config:set ADMIN_PASSWORD="dinero2591" -a $APP_NAME
heroku config:set DEFAULT_CHANNEL="dinero_555" -a $APP_NAME
heroku config:set DEFAULT_CHANNEL_URL="t.me/dinero_555" -a $APP_NAME

echo "📋 Checking config vars..."
heroku config -a $APP_NAME

echo "🔄 Restarting app..."
heroku restart -a $APP_NAME

echo "📊 Checking logs..."
heroku logs --tail -a $APP_NAME