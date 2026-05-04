export interface Page {
  id: string;
  slug: string;
  title: string;
  description?: string;
  status: "draft" | "published" | "archived";
  version: number;
  seo_meta: Record<string, any>;
  sections: Section[];
  created_at: string;
  updated_at: string;
}

export interface Section {
  id: string;
  page_id: string;
  type: SectionType;
  sort_order: number;
  props: Record<string, any>;
  styling: Record<string, any>;
  visible: boolean;
}

export type SectionType =
  | "hero" | "cta" | "text_block" | "image_block"
  | "product_grid" | "testimonials" | "faq"
  | "header" | "footer" | "form";

export interface Product {
  id: string;
  name: string;
  slug: string;
  description?: string;
  short_description?: string;
  price: number;
  old_price?: number;
  currency: string;
  in_stock: boolean;
  images: ProductImage[];
  category_id?: string;
  nutrition: Record<string, any>;
  is_featured: boolean;
  is_new: boolean;
}

export interface ProductImage {
  url: string;
  alt?: string;
  is_primary?: boolean;
}

export interface ProductCategory {
  id: string;
  name: string;
  slug: string;
  description?: string;
  image_url?: string;
}

export interface Order {
  id: string;
  order_number: string;
  status: OrderStatus;
  customer_name?: string;
  customer_phone?: string;
  customer_email?: string;
  customer_comment?: string;
  pickup_location_id?: string;
  items: OrderItem[];
  items_count: number;
  subtotal: number;
  total: number;
  payment_status: string;
  created_at: string;
}

export type OrderStatus =
  | "cart" | "pending" | "confirmed"
  | "preparing" | "ready" | "picked_up" | "cancelled";

export interface OrderItem {
  product_id: string;
  product_name: string;
  product_slug: string;
  quantity: number;
  price: number;
  total: number;
  image_url?: string;
}

export interface PickupLocation {
  id: string;
  name: string;
  address: string;
  short_address?: string;
  phone?: string;
  working_hours: Record<string, string>;
  latitude?: number;
  longitude?: number;
  features: string[];
}

export interface Lead {
  id: string;
  name?: string;
  phone?: string;
  email?: string;
  message?: string;
  status: string;
  created_at: string;
}
