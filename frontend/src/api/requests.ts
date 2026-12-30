import { PageProduct, Category, CategoryDetail, Layout, Product, SearchResult, PageOrderSummary, OrderDetail, PageUser, RecModel } from "@/api/types";


// Sends GET request, returns JSON. Any error status -> exception
async function get<T>(path: string): Promise<T> {
  const response = await fetch("/api" + path);
  if (!response.ok) throw new Error(`Error ${response.status}: ${path}`);
  return response.json();
}

export const getCategories  = () => get<Category[]>("/categories");
export const getCategoryDetail = (id: string) => get<CategoryDetail>(`/categories/${id}`);
export const getAisleProducts = (id: string, offset: number) => get<PageProduct>(`/aisles/${id}/products?offset=${offset}&limit=50`);
export const getProduct = (id: string) => get<Product>(`/products/${id}`);
// no text -> everything
export const getSearch = (text: string, offset: number) => get<SearchResult>(`/search?offset=${offset}&limit=50${text && `&q=${encodeURIComponent(text)}`}`);
export const getOrders = (userId: number) => get<PageOrderSummary>(`/users/${userId}/orders?limit=50`);
export const getOrder = (userId: number, number: string) => get<OrderDetail>(`/users/${userId}/orders/${number}`);
// no query -> all users
export const getUsers = (query: string, offset: number) => get<PageUser>(`/users?offset=${offset}&limit=50${query && `&query=${query}`}`);
export const getRecModels = () => get<RecModel[]>("/rec-models");
export const getRecommendations = (userId: number, model: string) => get<Layout>(`/users/${userId}/recommendations?model=${model}`);
