# EmailJS Debug Guide

## 🚨 **IMMEDIATE SOLUTION**

**Use the code from database:** `575794`

1. **Go to your 2FA input field**
2. **Enter:** `575794`
3. **Click "Verify & Sign In"**
4. **You'll be logged in!**

---

## 🔍 **Why EmailJS Isn't Working**

### **Possible Issues:**

1. **EmailJS Service Inactive**
   - Check: https://dashboard.emailjs.com/
   - Verify service `service_mxfg7nm` is active

2. **Template Not Found**
   - Check template `template_6clrpg4` exists
   - Verify template is published

3. **CORS Issues**
   - EmailJS should handle this automatically
   - Check browser console for CORS errors

4. **Email Going to Spam**
   - Check spam/junk folder
   - Check promotions tab in Gmail

5. **Rate Limiting**
   - EmailJS has sending limits
   - Wait a few minutes between attempts

---

## 🧪 **Test EmailJS Directly**

### **Option 1: Browser Test**
1. Open: `http://127.0.0.1:8080/test_emailjs.html`
2. Click "Send Test Email"
3. Check console for errors
4. Check your email

### **Option 2: Check Browser Console**
1. Open browser console (F12)
2. Look for these messages:
   ```
   Generated 2FA code: 123456
   Storing 2FA code in backend...
   Sending email via EmailJS...
   EmailJS error: [error details]
   ```

### **Option 3: Manual EmailJS Test**
```javascript
// Run this in browser console
emailjs.send('service_mxfg7nm', 'template_6clrpg4', {
  to_email: 'tebogo2004sebopela@gmail.com',
  to_name: 'Tebogo',
  verification_code: '123456',
  platform_name: 'Menilinks BI Platform'
}, 'nMUp9aNzoppox_mR7').then(console.log).catch(console.error);
```

---

## 🔧 **Quick Fixes**

### **Fix 1: Check EmailJS Dashboard**
1. Go to: https://dashboard.emailjs.com/
2. Login with your account
3. Check if service is active
4. Check if template exists
5. Check email delivery logs

### **Fix 2: Verify Configuration**
```javascript
// Check these values in browser console
console.log('Service ID:', 'service_mxfg7nm');
console.log('Template ID:', 'template_6clrpg4');
console.log('Public Key:', 'nMUp9aNzoppox_mR7');
```

### **Fix 3: Test with Different Email**
Try sending to a different email address to see if it's a delivery issue.

### **Fix 4: Check Spam Folder**
- Gmail: Check Spam, Promotions, Updates tabs
- Yahoo: Check Spam folder
- Outlook: Check Junk folder

---

## 🎯 **Immediate Workaround**

Since EmailJS isn't working, here are your options:

### **Option A: Use Database Code (Fastest)**
```
Code: 575794
Just enter this in the 2FA field!
```

### **Option B: Generate New Code**
```bash
python3 manage_2fa.py
# Select option 4, enter "Tebogo"
```

### **Option C: Disable 2FA Temporarily**
```bash
python3 manage_2fa.py
# Select option 2, enter "Tebogo"
```

---

## 📧 **EmailJS Configuration Check**

### **Required Settings:**
- ✅ Service ID: `service_mxfg7nm`
- ✅ Template ID: `template_6clrpg4`
- ✅ Public Key: `nMUp9aNzoppox_mR7`

### **EmailJS Dashboard Steps:**
1. Go to: https://dashboard.emailjs.com/
2. Check "Services" tab
3. Verify `service_mxfg7nm` is active
4. Check "Email Templates" tab
5. Verify `template_6clrpg4` exists and is published
6. Check "Email Logs" for delivery status

---

## 🐛 **Common Error Messages**

### **"Service not found"**
- Check service ID is correct
- Verify service is active in dashboard

### **"Template not found"**
- Check template ID is correct
- Verify template is published

### **"Invalid public key"**
- Check public key is correct
- Verify key is active

### **"CORS error"**
- EmailJS should handle this
- Check if domain is whitelisted

### **"Rate limit exceeded"**
- Wait a few minutes
- Check sending limits in dashboard

---

## ✅ **Quick Test Commands**

### **Test EmailJS Service:**
```bash
# Check if service is reachable
curl -s "https://api.emailjs.com/api/v1.0/email/send" \
  -H "Content-Type: application/json" \
  -d '{"service_id":"service_mxfg7nm","template_id":"template_6clrpg4","user_id":"nMUp9aNzoppox_mR7"}'
```

### **Check Current OTP:**
```bash
python3 manage_2fa.py
# Select option 4, enter "Tebogo"
```

---

## 🎉 **Bottom Line**

**For now, just use the code:** `575794`

The EmailJS integration is implemented but may need configuration tweaks. The fallback mechanism ensures you can always login using the database code.

**Next steps:**
1. Use code `575794` to login now
2. Check EmailJS dashboard for configuration issues
3. Test EmailJS with the provided test file
4. Fix any configuration issues found

---

**Status:** EmailJS implemented but needs debugging  
**Workaround:** Use database code `575794`  
**Priority:** Login first, fix EmailJS later

