import { PageProduct, Category, CategoryDetail } from "@/api/types";


// Sends GET request, returns JSON. Any error status -> exception
async function get<T>(path: string): Promise<T> {
  const response = await fetch("/api" + path);
  if (!response.ok) throw new Error(`Error ${response.status}: ${path}`);
  return response.json();
}

export const getCategories  = () => get<Category[]>("/categories");
export const getCategoryDetail = (id: string) => get<CategoryDetail>(`/categories/${id}`);
export const getAisleProducts = (id: string) => get<PageProduct>(`/aisles/${id}/products`);