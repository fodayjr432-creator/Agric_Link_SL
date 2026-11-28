export type BackendRole = "administrator" | "farmer" | "buyer" | "transporter";
export type BuyerType = "individual" | "business";
export type AuthenticatedUser = {
  id: string;
  username: string;
  email: string;
  role: BackendRole;
  phone: string;
  full_name: string;
  district: string;
  is_active: boolean;
};

export type FarmerProfile = {
  id: string;
  user_id: string;
  username: string;
  farm_location: string;
  farm_size_hectares: number | null;
  community: string;
  created_at: string;
  updated_at: string;
};

export type BuyerProfile = {
  id: string;
  user_id: string;
  username: string;
  buyer_type: BuyerType;
  business_name: string;
  created_at: string;
  updated_at: string;
};

export type TransporterProfile = {
  id: string;
  user_id: string;
  username: string;
  vehicle_type: string;
  vehicle_capacity_kg: number | string;
  operating_locations: string;
  availability_status: "available" | "unavailable" | "busy";
  created_at: string;
  updated_at: string;
};

export type RoleProfile = FarmerProfile | BuyerProfile | TransporterProfile;
