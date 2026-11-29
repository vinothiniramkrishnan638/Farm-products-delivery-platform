# Village Fresh – Official Login Credentials Reference

This document contains all default login credentials for the three user roles (**Admin**, **Customer**, and **Delivery Partner**). Keep this file handy for development, testing, and portfolio demonstrations.

---

## 1. Role Quick Reference Table

| Role | Portal URL | Login Identifier (Email or Mobile) | Password | Access & Dashboard |
| :--- | :--- | :--- | :--- | :--- |
| **Administrator** | `/admin/login` | `admin@farm.com` *or* `8888888888` | `adminpassword123` | Full admin controls (Products, Orders, Partners, Reports) |
| **Customer** | `/login` | `customer@farm.com` *or* `9876543210` | `customer123` | Product shopping, Cart, Checkout, Order Tracking |
| **Delivery Partner**| `/delivery/login` | `delivery@farm.com` *or* `9123456780` | `delivery123` | Assigned orders list, Delivery status progression |

---

## 2. Detailed Role Credentials

### 👨‍💼 Administrator Account
* **Role:** Platform Administrator (Executive & Inventory Control)
* **Login URL:**
  * Local: `http://localhost:5173/admin/login`
  * Live: `https://farm-products-delivery-platform.vercel.app/admin/login`
* **Email:** `admin@farm.com`
* **Mobile Number:** `8888888888`
* **Password:** `adminpassword123`
* **Admin ID:** `ADM001`
* **What you can test:**
  * Add, edit, and restock products.
  * Assign pending orders to delivery partners.
  * View real-time sales and AI business analytics.
  * Enable/disable customer or delivery partner accounts.

---

### 🛒 Customer Demo Account
* **Role:** Village Fresh Retail Shopper
* **Login URL:**
  * Local: `http://localhost:5173/login`
  * Live: `https://farm-products-delivery-platform.vercel.app/login`
* **Email:** `customer@farm.com`
* **Mobile Number:** `9876543210`
* **Password:** `customer123`
* **Customer ID:** `CUS001`
* **Name:** Ramesh Kumar
* **Village:** Madurai Rural
* **What you can test:**
  * Browse dairy, poultry, seafood, and meat catalog.
  * View **AI Personalized Recommendations** on the dashboard.
  * Add products to cart and checkout with Cash on Delivery (COD).
  * Chat with the **AI Farm Assistant** in English or தமிழ்.
  * Track active order status with the live timeline.

> **Tip:** You can also register a brand-new customer anytime via the `/register` page using any mobile number and password.

---

### 🚚 Delivery Partner Demo Account
* **Role:** Field Logistics & Delivery Driver
* **Login URL:**
  * Local: `http://localhost:5173/delivery/login`
  * Live: `https://farm-products-delivery-platform.vercel.app/delivery/login`
* **Email:** `delivery@farm.com`
* **Mobile Number:** `9123456780`
* **Password:** `delivery123`
* **Partner ID:** `DP001`
* **Name:** Murugan Delivery
* **Status:** Active
* **What you can test:**
  * View orders assigned to this partner by Admin.
  * Update delivery progression status:  
    `Assigned` ➔ `Accepted` ➔ `Picked Up` ➔ `Out for Delivery` ➔ `Delivered`
  * Watch the customer's order tracking screen automatically reflect the partner's status updates in real time!

---

## 3. Role Switcher Shortcut
If you want a one-click launcher to jump between roles:
* Visit the Home landing page: `/` (`http://localhost:5173/` or live site).
* It provides direct buttons for:
  1. **Customer Portal**
  2. **Admin Portal**
  3. **Delivery Portal**

---

## 4. Resetting or Creating New Credentials
* **To create another Admin:** If no admin exists in a fresh database, send a POST request to `/api/admin/bootstrap`.
* **To create another Delivery Partner:** Log in as Admin ➔ Go to **Delivery Partners** ➔ Click **Add Partner**.
* **To create another Customer:** Go to `/register` in the browser and fill in the details.
