# 🚀 Churn Recommendations - BI Frontend Guide

## 📍 How to Access Recommendations

### **Primary Access Routes:**
1. **Main Navigation:** Click on "Churn Prediction" in the left sidebar
2. **Direct URL:** Navigate to `/churn-prediction` or `/churn`
3. **Default Tab:** The page opens with the "Recommendations" tab active by default

### **Navigation Structure:**
```
Churn Prediction Page
├── 🎯 Recommendations (Default Tab)
├── 📊 Dashboard
├── ⚠️ Predictions
├── 🚨 Alerts
├── 👥 Retention Actions
└── ⚙️ Model Management
```

## 🎯 Recommendations Tab Features

### **Summary Dashboard Cards:**
- **Total Recommendations:** Count of all actionable recommendations
- **Expected Revenue:** Total potential revenue from implementing recommendations
- **Estimated Cost:** Total cost to implement all recommendations
- **ROI Multiplier:** Expected return on investment

### **Priority Distribution:**
- **Critical:** Immediate action required (24 hours)
- **High:** Urgent action needed (72 hours)
- **Medium:** Standard response time (1 week)

### **Recommendation Categories:**
1. **🚨 Immediate Actions**
   - Customer inactivity alerts
   - Volume decline responses
   - Critical response time: 24-72 hours

2. **🔄 Retention Strategies**
   - New customer onboarding
   - Payment terms optimization
   - Customer tenure analysis

3. **💰 Revenue Recovery**
   - Margin optimization
   - Cross-selling opportunities
   - Product portfolio expansion

4. **🌟 Experience Improvements**
   - Service quality enhancements
   - Communication frequency
   - Complaint resolution

5. **🏆 Competitive Analysis**
   - Competitive threat assessment
   - Premium service offerings
   - Value proposition optimization

## 📊 Customer Risk Table

### **Information Displayed:**
- Customer name and ID
- Risk level (Medium/High)
- Churn probability percentage
- Current revenue
- Revenue at risk
- Action buttons for detailed view

### **Risk Classifications:**
- **🟡 Medium Risk:** 40% - 69% churn probability
- **🔴 High Risk:** 70% - 100% churn probability
- **🟢 Low Risk:** 0% - 39% churn probability (no recommendations)

## 🎯 Individual Recommendation Details

### **Each Recommendation Shows:**
- **Action Title:** Clear description of what to do
- **Category:** Type of recommendation
- **Priority Level:** Critical/High/Medium with color coding
- **Description:** Detailed explanation of the recommendation
- **Customer Context:** Risk level and churn probability
- **Business Metrics:**
  - Estimated cost (ZAR)
  - Expected revenue recovery (ZAR)
  - ROI multiplier
  - Success probability
- **Response Time:** Hours to respond
- **Execution Steps:** Numbered action plan

## 🔄 How to Use Recommendations

### **1. Review Priority Levels:**
- Start with **Critical** recommendations (24-hour response)
- Follow with **High** priority items (72-hour response)
- Plan **Medium** priority actions (1-week timeline)

### **2. Analyze Business Impact:**
- Compare estimated costs vs. expected revenue
- Focus on high ROI recommendations first
- Consider success probability when planning

### **3. Execute Action Plans:**
- Follow the detailed execution steps
- Track response times for each priority level
- Monitor customer engagement after actions

### **4. Refresh Data:**
- Click the "Refresh" button to get latest recommendations
- Recommendations update based on new churn predictions
- Monitor changes in customer risk levels

## 🎨 UI Features

### **Color Coding:**
- **🔴 Red:** Critical priority, high risk
- **🟠 Orange:** High priority
- **🟡 Yellow:** Medium priority
- **🟢 Green:** Success metrics, revenue
- **🔵 Blue:** Information, execution steps

### **Interactive Elements:**
- Hover effects on recommendation cards
- Clickable customer details
- Expandable execution steps
- Responsive design for all screen sizes

### **Data Formatting:**
- Currency displayed in ZAR (South African Rand)
- Percentages with 1 decimal place
- ROI multipliers with 1 decimal place
- Time in hours for response requirements

## 🚀 Getting Started

### **First Steps:**
1. Navigate to `/churn-prediction`
2. Review the summary dashboard cards
3. Check priority distribution
4. Start with Critical priority recommendations
5. Follow execution steps for each action

### **Regular Monitoring:**
- Check recommendations daily for Critical items
- Review weekly for High priority items
- Plan monthly for Medium priority items
- Refresh data before important meetings

### **Success Metrics:**
- Track implementation of recommendations
- Monitor customer retention rates
- Measure revenue recovery vs. costs
- Review ROI improvements over time

## 🔧 Technical Details

### **API Endpoints Used:**
- `/api/churn/recommendations/` - Get all recommendations
- `/api/churn/recommendations/{customer_id}/` - Customer-specific details
- `/api/churn/recommendations-insights/` - Analytics and insights

### **Data Refresh:**
- Automatic refresh on page load
- Manual refresh button available
- Real-time data from backend churn predictions
- Fallback to legacy recommendations if enhanced service unavailable

### **Browser Compatibility:**
- Modern browsers (Chrome, Firefox, Safari, Edge)
- Responsive design for mobile and tablet
- Progressive Web App features supported

---

## 📞 Support

For technical support or questions about the recommendations system:
- Check the backend logs for API errors
- Verify churn prediction model status
- Contact the development team for enhancements

---

**Last Updated:** September 2024  
**Version:** 1.0  
**Frontend Framework:** React 18  
**UI Library:** Tailwind CSS + Heroicons
