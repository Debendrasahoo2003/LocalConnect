"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import {
  useQuery,
  useInfiniteQuery,
  useMutation,
  useQueryClient,
  type QueryKey,
  type QueryFunction,
  type UseQueryOptions,
} from "@tanstack/react-query";
import { apiGet } from "@/lib/api-client";
import type { PaginatedResponse, FilterParams } from "@/types";

interface PaginatedQueryParams {
  page?: number;
  per_page?: number;
  sort_by?: string;
  sort_order?: "asc" | "desc";
  search?: string;
  [key: string]: unknown;
}

export function usePaginatedQuery<T>(
  queryKey: QueryKey,
  endpoint: string,
  params: PaginatedQueryParams = {},
  options?: Omit<
    UseQueryOptions<PaginatedResponse<T>>,
    "queryKey" | "queryFn"
  >
) {
  return useQuery<PaginatedResponse<T>>({
    queryKey: [...queryKey, params],
    queryFn: () =>
      apiGet<PaginatedResponse<T>>(endpoint, params as Record<string, unknown>),
    ...options,
  });
}

export function useInfiniteScroll<T>(
  queryKey: QueryKey,
  endpoint: string,
  params: Omit<PaginatedQueryParams, "page"> = {}
) {
  return useInfiniteQuery<PaginatedResponse<T>>({
    queryKey: [...queryKey, "infinite", params],
    queryFn: async ({ pageParam = 1 }) => {
      const response = await apiGet<PaginatedResponse<T>>(endpoint, {
        ...params,
        page: pageParam,
      } as Record<string, unknown>);
      return response;
    },
    getNextPageParam: (lastPage) =>
      lastPage.has_next ? lastPage.page + 1 : undefined,
    initialPageParam: 1,
    staleTime: 30 * 1000,
  });
}

export function useSearch<T>(
  searchEndpoint: string,
  searchParams: FilterParams = {}
) {
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedQuery(query);
    }, 300);
    return () => clearTimeout(timer);
  }, [query]);

  const enabled = debouncedQuery.length >= 2;

  const results = useQuery({
    queryKey: ["search", searchEndpoint, debouncedQuery, searchParams],
    queryFn: () =>
      apiGet<PaginatedResponse<T>>(searchEndpoint, {
        q: debouncedQuery,
        ...searchParams,
      } as Record<string, unknown>),
    enabled,
    staleTime: 30 * 1000,
  });

  return {
    query,
    setQuery,
    debouncedQuery,
    results,
    isSearching: enabled && results.isLoading,
  };
}

export function useOptimisticUpdate<TData, TVariables>(
  queryKey: QueryKey,
  updateFunction: (variables: TVariables) => Promise<TData>,
  optimisticUpdate: (oldData: TData | undefined, variables: TVariables) => TData,
  revalidateKeys: QueryKey[] = []
) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: updateFunction,
    onMutate: async (variables) => {
      await queryClient.cancelQueries({ queryKey });
      const previousData = queryClient.getQueryData<TData>(queryKey);
      queryClient.setQueryData<TData>(queryKey, (old) =>
        optimisticUpdate(old, variables)
      );
      return { previousData };
    },
    onError: (_err, _variables, context) => {
      if (context?.previousData) {
        queryClient.setQueryData(queryKey, context.previousData);
      }
    },
    onSettled: () => {
      revalidateKeys.forEach((key) => {
        queryClient.invalidateQueries({ queryKey: key });
      });
      queryClient.invalidateQueries({ queryKey });
    },
  });
}

export function useIntersectionObserver(
  options?: IntersectionObserverInit
) {
  const targetRef = useRef<HTMLDivElement | null>(null);
  const [isIntersecting, setIsIntersecting] = useState(false);

  useEffect(() => {
    const target = targetRef.current;
    if (!target) return;

    const observer = new IntersectionObserver(([entry]) => {
      setIsIntersecting(entry?.isIntersecting ?? false);
    }, options);

    observer.observe(target);

    return () => {
      observer.disconnect();
    };
  }, [options]);

  return { targetRef, isIntersecting };
}
