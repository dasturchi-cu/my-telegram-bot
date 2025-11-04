#!/bin/bash
echo "=================================================="
echo "🔥 FIREBASE SECURITY RULES DEPLOYMENT"
echo "=================================================="
echo ""
echo "This script will deploy the updated Firestore security rules"
echo "to fix the notification history permission errors."
echo ""
# Navigate to project root
cd "$(dirname "$0")"
echo "📍 Current directory: $(pwd)"
echo ""
# Check if Firebase CLI is installed
if ! command -v firebase &> /dev/null; then     echo "❌ Firebase CLI not found!";     echo "📥 Please install it first:";     echo "   npm install -g firebase-tools";     exit 1; fi
echo "✅ Firebase CLI found: $(firebase --version)"
echo ""
# Check if user is logged in
if ! firebase projects:list &> /dev/null; then     echo "🔑 Please login to Firebase first:";     firebase login; fi
echo "👤 Current user: $(firebase login:list | head -1)"
echo ""
# Set the project
echo "🎯 Setting Firebase project to galata-4439b..."
firebase use galata-4439b
echo ""
echo "📝 Deploying Firestore security rules..."
echo ""
# Deploy the rules
firebase deploy --only firestore:rules
if [ $? -eq 0 ]; then     echo "";     echo "==================================================";     echo "✅ DEPLOYMENT SUCCESSFUL!";     echo "==================================================";     echo "";     echo "🎉 Firestore security rules have been deployed!";     echo "📱 Notification history should now work properly.";     echo "🧪 Test the notification system in your app.";     echo ""; else     echo "";     echo "==================================================";     echo "❌ DEPLOYMENT FAILED!";     echo "==================================================";     echo "";     echo "🔍 Possible solutions:";     echo "1. Make sure you're logged in: firebase login";     echo "2. Check project access: firebase projects:list";     echo "3. Verify project ID: firebase use galata-4439b";     echo "4. Deploy manually via Firebase Console";     echo ""; fi
echo "Press any key to continue..."
read -n 1 -s
#!/bin/bash
echo "=================================================="
echo "🔥 FIREBASE SECURITY RULES DEPLOYMENT"
echo "=================================================="
echo ""
echo "This script will deploy the updated Firestore security rules"
echo "to fix the notification history permission errors."
echo ""
# Navigate to project root
cd "$(dirname "$0")"
echo "📍 Current directory: $(pwd)"
echo ""
# Check if Firebase CLI is installed
if ! command -v firebase &> /dev/null; then     echo "❌ Firebase CLI not found!";     echo "📥 Please install it first:";     echo "   npm install -g firebase-tools";     exit 1; fi
echo "✅ Firebase CLI found: $(firebase --version)"
echo ""
# Check if user is logged in
if ! firebase projects:list &> /dev/null; then     echo "🔑 Please login to Firebase first:";     firebase login; fi
echo "👤 Current user: $(firebase login:list | head -1)"
echo ""
# Set the project
echo "🎯 Setting Firebase project to galata-4439b..."
firebase use galata-4439b
echo ""
echo "📝 Deploying Firestore security rules..."
echo ""
# Deploy the rules
firebase deploy --only firestore:rules
if [ $? -eq 0 ]; then     echo "";     echo "==================================================";     echo "✅ DEPLOYMENT SUCCESSFUL!";     echo "==================================================";     echo "";     echo "🎉 Firestore security rules have been deployed!";     echo "📱 Notification history should now work properly.";     echo "🧪 Test the notification system in your app.";     echo ""; else     echo "";     echo "==================================================";     echo "❌ DEPLOYMENT FAILED!";     echo "==================================================";     echo "";     echo "🔍 Possible solutions:";     echo "1. Make sure you're logged in: firebase login";     echo "2. Check project access: firebase projects:list";     echo "3. Verify project ID: firebase use galata-4439b";     echo "4. Deploy manually via Firebase Console";     echo ""; fi
echo "Press any key to continue..."
read -n 1 -s
