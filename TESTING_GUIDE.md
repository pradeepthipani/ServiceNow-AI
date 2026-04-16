# Testing Guide - AI Farming Assistant 

## 🌐 Access the App
**URL**: http://localhost:8000/web-app.html

## 📋 Test Scenario 1: Complete Registration & Login

### Step 1: Register a New Account
1. Open the app - you'll see the **Login Page**
2. Click **"Don't have account? Create one →"**
3. Fill in the registration form:
   - **Full Name**: `Farmer Name`
   - **Phone Number**: `9876543210`
   - **Farm Location**: `Punjab, India`
   - **Farm Size**: `25`
   - **Password**: `password123`
4. Click **"Create Account"**
5. ✅ You should be logged in and see the **Dashboard**

### Step 2: Verify User Profile Display
- Check header - should show your name and location
- Check Dashboard welcome message - should have your first name
- Check Field Overview - should show farm size (25 acres)

---

## 🔐 Test Scenario 2: Login & Logout

### Step 1: Logout
- Click **"Logout"** button in top-right corner
- Confirm the logout action
- ✅ Should return to **Login Page**

### Step 2: Login with Saved Credentials
1. Enter phone number: `9876543210`
2. Enter password: `password123`
3. Click **"Login"**
4. ✅ Should see your profile information and dashboard

---

## 📷 Test Scenario 3: Plant Scanning & Analysis

### Step 1: Upload Plant Image
1. Navigate to **"Scan Plant"** section (click nav button or card)
2. Click on the **upload box** (with 📸 icon)
3. Select any image from your computer (JPG/PNG)
4. ✅ Image should:
   - Preview with your uploaded photo
   - Show plant analysis results:
     - Plant Type (randomized)
     - Health Status (randomized)
     - Growth Stage (randomized)

### Step 2: Get Water Recommendation
1. Click **"Get Water Recommendation"** button
2. Water recommendation modal opens
3. ✅ Should see calculated water amount for the plant

### Step 3: Scan Another Plant
1. Click **"Scan Another"** button
2. ✅ Form resets, upload box visible again

---

## 💧 Test Scenario 4: Smart Water Calculation

### Step 1: Open Water Recommendation Modal
- Click **"Get Custom Schedule"** button on any irrigation card
- OR click **"Get Water Recommendation"** after scanning a plant

### Step 2: Test Water Calculation Logic

**Test Case 1: Corn at 28°C, 40% Soil Moisture**
- Select: **Corn** 
- Temperature: **28**
- Soil Moisture: **40**
- Click **"Get Custom Schedule"**
- ✅ Expected: ~25 liters/acre (base 25, no adjustments)
- Irrigation: **Drip Irrigation**
- Frequency: **Every 3 days**

**Test Case 2: Corn at 35°C, 30% Soil Moisture** (Hot + Dry)
- Select: **Corn**
- Temperature: **35**
- Soil Moisture: **30**
- Click **"Get Custom Schedule"**
- ✅ Expected: ~37 liters/acre (+5 for hot, +7 for dry)
- Should recommend more frequent watering

**Test Case 3: Wheat at 18°C, 75% Soil Moisture** (Cold + Wet)
- Select: **Wheat**
- Temperature: **18**
- Soil Moisture: **75**
- Click **"Get Custom Schedule"**
- ✅ Expected: ~10 liters/acre (18-3 for cold, -5 for wet, minimum 10)
- Irrigation: **Sprinkler Irrigation**
- Frequency: **Every 5 days**

**Test Case 4: Rice at 32°C, 20% Soil Moisture** (Hot + Very Dry)
- Select: **Rice**
- Temperature: **32**
- Soil Moisture: **20**
- ✅ Expected: High water amount (~57 liters - rice needs lots of water)
- Irrigation: **Flood Irrigation**

### Step 3: Verify All Crops
Test for each crop:
- ✅ **Corn**: Drip, Every 3 days
- ✅ **Wheat**: Sprinkler, Every 5 days
- ✅ **Rice**: Flood, Daily
- ✅ **Cotton**: Drip, Every 4 days
- ✅ **Tomato**: Drip, Daily

### Step 4: Save Recommendation
1. Click **"Save Recommendation"** button
2. ✅ Success message should appear
3. Modal closes

---

## 🎯 Test Scenario 5: Navigation

### Test All Navigation Buttons
1. Click each **navigation button** in the top bar:
   - ✅ **Dashboard** - scrolls to dashboard
   - ✅ **Scan Plant** - scrolls to plant scanner
   - ✅ **Field** - scrolls to field overview
   - ✅ **Crops** - scrolls to crop recommendations
   - ✅ **Irrigation** - scrolls to water schedule
   - ✅ **Analytics** - scrolls to analytics card
   - ✅ **Alerts** - scrolls to alerts section

2. Quick access buttons on Dashboard:
   - ✅ **Scan Plant emoji** button navigates to plant scanner
   - ✅ **Water emoji** button navigates to irrigation

---

## 📊 Test Scenario 6: Data Persistence

### Step 1: Verify LocalStorage
1. Register/Login with test account
2. Close the browser tab completely
3. Reopen: http://localhost:8000/web-app.html
4. ✅ Should still be logged in with:
   - Your name displayed
   - Your farm location
   - Your farm size

### Step 2: Verify Session Logout
1. Click **"Logout"** button
2. ✅ All user data should be cleared
3. Should return to login page
4. Refresh the page
5. ✅ Still on login page (session removed)

---

## 🐛 Bug Testing Checklist

### Form Validation ✅
- [ ] Try login with empty fields - should show alert
- [ ] Try register with empty fields - should show alert
- [ ] Try login with <10 digit phone - should show validation error
- [ ] Try register and all fields show properly

### UI Responsiveness ✅
- [ ] Test on desktop (full width)
- [ ] Test on tablet (medium width)  
- [ ] Test on mobile (narrow width)
- [ ] All cards should wrap properly

### Modal Functionality ✅
- [ ] Water modal opens correctly
- [ ] Close button (X) works
- [ ] Clicking outside modal closes it
- [ ] Form inputs work properly

### Image Upload ✅
- [ ] Upload button is clickable
- [ ] Image preview displays correctly
- [ ] Reset button clears the form
- [ ] Works with JPG, PNG formats

---

## 📊 Expected Results Summary

### ✅ Core Features Working
- [x] Login/Registration system
- [x] Farmer profile data collection
- [x] Session persistence (localStorage)
- [x] User logout
- [x] Plant image upload
- [x] Plant analysis (AI simulation)
- [x] Water calculation algorithm
- [x] Irrigation recommendations
- [x] Dashboard personalization
- [x] Responsive design

### ✅ Performance
- [x] Page loads quickly (<2s)
- [x] Smooth animations
- [x] No console errors
- [x] All buttons responsive

### ✅ User Experience
- [x] Intuitive navigation
- [x] Clear form labels
- [x] Helpful placeholder text
- [x] Professional design
- [x] Touch-friendly interface

---

## 🎮 Test Account
After registration, your credentials are stored locally. You can:
1. Log out and log back in
2. Use the same credentials any time
3. Register multiple accounts (overwritten in localStorage)

**Ready to test?** Visit: http://localhost:8000/web-app.html
