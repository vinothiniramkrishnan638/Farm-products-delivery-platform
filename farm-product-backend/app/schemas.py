from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict

class CustomerRegister(BaseModel):
    full_name: str
    mobile_number: str
    email: EmailStr
    village: str
    password: str

class CustomerLogin(BaseModel):
    login_id: Optional[str] = None
    mobile_number: Optional[str] = None
    password: str

class ForgotPasswordRequest(BaseModel):
    login_id: str

class SendOtpRequest(BaseModel):
    mobile_number: str
    

class VerifyOtpRequest(BaseModel):
    mobile_number: str
    otp: str

class CustomerProfile(BaseModel):
    customer_id: str
    full_name: str
    mobile_number: str
    email: str
    village: str

    model_config = ConfigDict(from_attributes=True)


class CategoryResponse(BaseModel):
    id: int
    category_name: str
    category_image: Optional[str] = None
    product_count: int

    model_config = ConfigDict(from_attributes=True)


class ProductResponse(BaseModel):
    id: int
    category_id: int
    product_name: str
    description: Optional[str] = None
    product_image: Optional[str] = None
    price: float
    stock: int
    unit: str
    is_featured: bool
    is_popular: bool

    model_config = ConfigDict(from_attributes=True)


class ProductDetailResponse(BaseModel):
    id: int
    category_id: int
    category_name: str
    product_name: str
    description: Optional[str] = None
    product_image: Optional[str] = None
    images: List[str] = []
    price: float
    stock: int
    unit: str
    is_featured: bool
    is_popular: bool


class CategoryProductsResponse(BaseModel):
    category_name: str
    products: List[ProductResponse]


class AddToCartRequest(BaseModel):
    product_id: int
    quantity: int = 1


class UpdateCartRequest(BaseModel):
    quantity: int


class CartItemResponse(BaseModel):
    cart_id: int
    product_id: int
    product_name: str
    product_image: Optional[str] = None
    price: float
    unit: str
    stock: int
    quantity: int
class AddressRequest(BaseModel):
    full_name: str
    mobile_number: str
    address: str
    village: str
    district: str
    state: str
    pincode: str
    landmark: Optional[str] = None
    is_default: bool = False


class AddressResponse(BaseModel):
    id: int
    full_name: str
    mobile_number: str
    address: str
    village: str
    district: str
    state: str
    pincode: str
    landmark: Optional[str] = None
    is_default: bool

    model_config = ConfigDict(from_attributes=True)


class PlaceOrderRequest(BaseModel):
    address_id: int
    payment_method: str


class OrderItemResponse(BaseModel):
    product_name: str
    product_image: Optional[str] = None
    quantity: int
    price: float


class OrderAddressResponse(BaseModel):
    full_name: str
    mobile_number: str
    address: str
    village: str
    district: str
    state: str
    pincode: str


class OrderDetailResponse(BaseModel):
    order_id: str
    total_amount: float
    delivery_charge: float
    payment_method: str
    order_status: str
    created_at: str
    delivery_partner_name: Optional[str] = None
    delivery_partner_mobile: Optional[str] = None
    estimated_delivery_time: Optional[str] = None
    delivery_address: OrderAddressResponse
    items: List[OrderItemResponse]


class PlaceOrderResponse(BaseModel):
    message: str
    order_id: str   
    
class OrderListResponse(BaseModel):
    order_id: str
    total_amount: float
    payment_method: str
    order_status: str
    created_at: str
    items: List[OrderItemResponse]


class OrderStatusHistoryResponse(BaseModel):
    status: str
    updated_at: str
    updated_by: Optional[str] = None


class TrackOrderResponse(BaseModel):
    order_id: str
    current_status: str
    history: List[OrderStatusHistoryResponse]


class SimpleMessageResponse(BaseModel):
    message: str
    
class AdminLoginRequest(BaseModel):
    login_id: str
    password: str


class AdminBootstrapRequest(BaseModel):
    full_name: str
    mobile_number: str
    password: str


class AdminProfileResponse(BaseModel):
    admin_id: str
    full_name: str
    mobile_number: str
    email: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class DashboardSummaryResponse(BaseModel):
    total_customers: int
    total_categories: int
    total_products: int
    total_orders: int
    pending_orders: int
    delivered_orders: int
    total_revenue: float


class AdminCategoryRequest(BaseModel):
    category_name: str
    category_image: Optional[str] = None


class AdminCategoryResponse(BaseModel):
    id: int
    category_name: str
    category_image: Optional[str] = None
    status: str
    product_count: int


class AdminProductRequest(BaseModel):
    product_name: str
    category_id: int
    price: float
    stock: int
    unit: str
    description: Optional[str] = None
    product_image: Optional[str] = None
    images: List[str] = []


class UpdateStockRequest(BaseModel):
    stock: int


class AdminProductResponse(BaseModel):
    id: int
    category_id: int
    product_name: str
    description: Optional[str] = None
    product_image: Optional[str] = None
    images: List[str] = []
    price: float
    stock: int
    unit: str
    status: str


class AdminOrderItemResponse(BaseModel):
    product_name: str
    quantity: int
    price: float


class AdminOrderListResponse(BaseModel):
    order_id: str
    customer_name: str
    total_amount: float
    payment_method: str
    order_status: str
    created_at: str
    delivery_partner_name: Optional[str] = None
    items: List[AdminOrderItemResponse]


class AdminOrderAddressResponse(BaseModel):
    address: str
    village: str
    district: str
    state: str
    pincode: str


class AdminOrderDetailResponse(BaseModel):
    order_id: str
    customer_name: str
    customer_mobile: str
    total_amount: float
    payment_method: str
    order_status: str
    created_at: str
    delivery_partner_name: Optional[str] = None
    estimated_delivery_time: Optional[str] = None
    delivery_address: AdminOrderAddressResponse
    items: List[AdminOrderItemResponse]


class UpdateOrderStatusRequest(BaseModel):
    status: str


class AssignDeliveryRequest(BaseModel):
    delivery_partner_name: str
class UpdateEstimatedDeliveryRequest(BaseModel): estimated_delivery_time: str

class AdminCustomerResponse(BaseModel):
    customer_id: str
    full_name: str
    mobile_number: str
    email: str
    village: str
    status: str
    total_orders: int
    
class DeliveryLoginRequest(BaseModel):
    login_id: str
    password: str


class DeliveryPartnerRequest(BaseModel):
    name: str
    mobile_number: str
    email: str
    password: Optional[str] = None


class DeliveryPartnerResponse(BaseModel):
    id: int
    partner_id: str
    name: str
    mobile_number: str
    email: str
    status: str
    assigned_orders_count: int


class DeliveryProfileResponse(BaseModel):
    partner_id: str
    name: str
    mobile_number: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class DeliveryDashboardSummaryResponse(BaseModel):
    today_deliveries: int
    pending_deliveries: int
    completed_deliveries: int


class AssignOrderRequest(BaseModel):
    order_id: str
    delivery_partner_id: int


class UpdateDeliveryStatusRequest(BaseModel):
    status: str


class AssignedOrderResponse(BaseModel):
    assignment_id: int
    order_id: str
    customer_name: str
    customer_mobile: str
    delivery_address: str
    total_amount: float
    payment_method: str
    order_status: str
    delivery_status: str


class DeliveryHistoryResponse(BaseModel):
    assignment_id: int
    order_id: str
    customer_name: str
    total_amount: float
    order_status: str
    delivered_at: Optional[str] = None


class PartnerAssignedOrderResponse(BaseModel):
    assignment_id: int
    order_id: str
    delivery_status: str


class DeliveryOrderItemResponse(BaseModel):
    product_name: str
    quantity: int
    price: float


class DeliveryOrderDetailResponse(BaseModel):
    order_id: str
    customer_name: str
    delivery_address: str
    total_amount: float
    items: List[DeliveryOrderItemResponse]


# AI Assistant & Chatbot Schemas
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    language: Optional[str] = "auto"


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    language: str
    intent: str
    suggested_actions: Optional[List[str]] = None
    context_data: Optional[dict] = None


class ChatHistoryItem(BaseModel):
    id: int
    user_message: str
    bot_response: str
    language: str
    intent: Optional[str] = None
    created_at: Optional[str] = None


# AI Recommendation Schemas
class RecommendedProductResponse(BaseModel):
    id: int
    product_name: str
    category_id: int
    category_name: str
    description: Optional[str] = None
    price: float
    stock: int
    unit: str
    product_image: Optional[str] = None
    match_percentage: int
    recommendation_reason: str


# AI Demand Forecasting Schemas
class DailyForecastPoint(BaseModel):
    date: str
    day_name: str
    predicted_units: int
    predicted_revenue: float
    seasonality_factor: float
    is_weekend: bool


class ProductForecastItem(BaseModel):
    product_id: int
    product_name: str
    category_name: str
    current_stock: int
    unit: str
    price: float
    predicted_7d_units: int
    predicted_7d_revenue: float
    stockout_risk: bool
    suggested_restock_units: int


class ForecastOverviewResponse(BaseModel):
    forecast_period_days: int
    total_predicted_revenue: float
    total_predicted_units: int
    model_confidence: str
    historical_orders_analyzed: int
    critical_stockout_alerts: List[dict]
    top_demand_products: List[ProductForecastItem]
    daily_trend: List[DailyForecastPoint]


# AI Smart Inventory & Food Waste Prevention Schemas
class PerishabilityItem(BaseModel):
    product_id: int
    product_name: str
    category_id: int
    category_name: str
    current_stock: int
    unit: str
    price: float
    shelf_life_days: int
    daily_sales_velocity: float
    days_of_supply: float
    spoilage_index: float
    spoilage_risk_level: str
    excess_spoilage_units: int
    potential_loss_value: float
    salvageable_revenue: float


class DiscountRecommendation(BaseModel):
    product_id: int
    product_name: str
    current_stock: int
    unit: str
    original_price: float
    discount_percentage: int
    discounted_price: float
    units_to_discount: int
    expected_velocity_lift: str
    reason: str
    badge_label: str


class InventoryOverviewResponse(BaseModel):
    total_products_monitored: int
    healthy_inventory_count: int
    at_risk_products_count: int
    total_potential_loss_value: float
    estimated_salvageable_revenue: float
    waste_prevention_score: str
    critical_spoilage_alerts: List[dict]
    discount_recommendations: List[DiscountRecommendation]


class FarmRescueDealResponse(BaseModel):
    product_id: int
    product_name: str
    category_name: str
    product_image: Optional[str] = None
    unit: str
    original_price: float
    discounted_price: float
    discount_percentage: int
    badge: str
    available_stock: int
    tagline: str


# Phase 6: AI Delivery Route Optimization Schemas
class RouteStopResponse(BaseModel):
    sequence_number: int
    order_id: str
    customer_name: str
    customer_phone: Optional[str] = None
    delivery_status: str
    total_amount: float
    address_line: str
    village: Optional[str] = None
    pincode: Optional[str] = None
    latitude: float
    longitude: float
    item_count: int
    leg_distance_km: float
    cumulative_distance_km: float
    estimated_arrival: str
    estimated_travel_mins: float
    directions_url: str


class RouteOptimizationResponse(BaseModel):
    hub: dict
    total_stops: int
    unoptimized_distance_km: float
    optimized_distance_km: float
    distance_saved_km: float
    percentage_distance_saved: float
    fuel_saved_liters: float
    co2_saved_kg: float
    estimated_total_time_mins: int
    route_polyline: List[dict]
    stops: List[RouteStopResponse]


# Phase 7: AI Business Intelligence & Conversational Analytics Schemas
class BIQueryRequest(BaseModel):
    query: str


class BIKeyMetric(BaseModel):
    label: str
    value: Any


class BIChartData(BaseModel):
    labels: List[str]
    datasets: List[dict]


class BIQueryResponse(BaseModel):
    query_type: str
    summary: str
    chart_type: str
    chart_data: BIChartData
    table_columns: List[str]
    table_data: List[dict]
    key_metrics: List[BIKeyMetric]





