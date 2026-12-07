export type TriState = "yes" | "no" | "unknown";
export type Species = "dog" | "cat" | "other";
export type Sex = "male" | "female" | "unknown";

export type Animal = {
  id: number;
  stay_id: number | null;
  stay_days?: number | null;
  stay_day_basis?: string | null;
  stay_day_note?: string | null;
  name: string;
  description?: string;
  species: Species;
  breed: string | null;
  age_months: number | null;
  sex: Sex;
  health_status: string;
  vaccinated: TriState;
  sterilized: TriState;
  dewormed: TriState;
  intake_date: string;
  intake_at: string;
  photo_url: string | null;
  dataset_scope?: "user" | "historical_demo" | "synthetic_demo";
  external_animal_id?: string | null;
  data_notes?: string[];
};

export type AnimalInput = {
  name: string;
  description?: string;
  species: Species;
  breed: string | null;
  age_months: number | null;
  sex: Sex;
  health_status: string;
  vaccinated: TriState;
  sterilized: TriState;
  dewormed: TriState;
  intake_date: string;
  photo_url: string | null;
};
