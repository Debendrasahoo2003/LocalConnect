"use client";

import { useMutation, useQuery, useQueryClient, useInfiniteQuery } from "@tanstack/react-query";
import { apiGet, apiPost, apiPut, apiDelete } from "@/lib/api-client";
import type {
  Post,
  PostListResponse,
  PostResponse,
  Comment,
  CommentResponse,
  Reaction,
  PaginatedResponse,
  APIResponse,
} from "@/types";

export function useFeed(params?: {
  page?: number;
  per_page?: number;
  neighborhood_id?: string;
}) {
  return useInfiniteQuery({
    queryKey: ["feed", params],
    queryFn: async ({ pageParam = 1 }) => {
      const response = await apiGet<PostListResponse>("/posts/feed", {
        ...params,
        page: pageParam,
      });
      return response;
    },
    getNextPageParam: (lastPage) =>
      lastPage.has_next ? lastPage.page + 1 : undefined,
    initialPageParam: 1,
    staleTime: 30 * 1000,
  });
}

export function useTrendingPosts(limit: number = 10) {
  return useQuery({
    queryKey: ["posts", "trending", limit],
    queryFn: () =>
      apiGet<Post[]>("/posts/trending", { limit }),
    staleTime: 5 * 60 * 1000,
  });
}

export function useNearbyPosts(params?: {
  latitude: number;
  longitude: number;
  radius?: number;
  page?: number;
}) {
  return useInfiniteQuery({
    queryKey: ["posts", "nearby", params],
    queryFn: async ({ pageParam = 1 }) => {
      const response = await apiGet<PostListResponse>("/posts/nearby", {
        ...params,
        page: pageParam,
      });
      return response;
    },
    getNextPageParam: (lastPage) =>
      lastPage.has_next ? lastPage.page + 1 : undefined,
    initialPageParam: 1,
    enabled: !!params?.latitude && !!params?.longitude,
  });
}

export function usePost(postId: string) {
  return useQuery({
    queryKey: ["post", postId],
    queryFn: () => apiGet<PostResponse>(`/posts/${postId}`),
    enabled: !!postId,
  });
}

export function useCreatePost() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: FormData) =>
      apiPost<PostResponse>("/posts", data, true),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["feed"] });
      queryClient.invalidateQueries({ queryKey: ["posts"] });
    },
  });
}

export function useUpdatePost() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: FormData }) =>
      apiPut<PostResponse>(`/posts/${id}`, data, true),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ["post", variables.id] });
      queryClient.invalidateQueries({ queryKey: ["feed"] });
      queryClient.invalidateQueries({ queryKey: ["posts"] });
    },
  });
}

export function useDeletePost() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (postId: string) => apiDelete<APIResponse<null>>(`/posts/${postId}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["feed"] });
      queryClient.invalidateQueries({ queryKey: ["posts"] });
    },
  });
}

export function useBookmarkPost() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (postId: string) =>
      apiPost<APIResponse<{ bookmarked: boolean }>>(`/posts/${postId}/bookmark`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["posts"] });
      queryClient.invalidateQueries({ queryKey: ["bookmarks"] });
    },
  });
}

export function useSharePost() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (postId: string) =>
      apiPost<APIResponse<{ share_count: number }>>(`/posts/${postId}/share`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["posts"] });
    },
  });
}

export function usePostReactions(postId: string) {
  return useQuery({
    queryKey: ["post-reactions", postId],
    queryFn: () =>
      apiGet<{
        reactions: Reaction[];
        counts: Record<string, number>;
      }>(`/posts/${postId}/reactions`),
    enabled: !!postId,
  });
}

export function useToggleReaction() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      targetId,
      targetType,
      reactionType,
    }: {
      targetId: string;
      targetType: "post" | "comment";
      reactionType: string;
    }) =>
      apiPost<APIResponse<{ reaction: Reaction | null; counts: Record<string, number> }>>(
        `/${targetType === "post" ? "posts" : "posts"}/${targetId}/react`,
        { reaction_type: reactionType }
      ),
    onSuccess: (_, variables) => {
      if (variables.targetType === "post") {
        queryClient.invalidateQueries({ queryKey: ["post-reactions", variables.targetId] });
        queryClient.invalidateQueries({ queryKey: ["post", variables.targetId] });
      }
    },
  });
}

export function useComments(postId: string) {
  return useQuery({
    queryKey: ["comments", postId],
    queryFn: () =>
      apiGet<PaginatedResponse<Comment>>(`/posts/${postId}/comments`),
    enabled: !!postId,
  });
}

export function useCreateComment() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      postId,
      data,
    }: {
      postId: string;
      data: FormData;
    }) => apiPost<CommentResponse>(`/posts/${postId}/comments`, data, true),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ["comments", variables.postId],
      });
      queryClient.invalidateQueries({ queryKey: ["post", variables.postId] });
    },
  });
}

export function useDeleteComment() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      postId,
      commentId,
    }: {
      postId: string;
      commentId: string;
    }) =>
      apiDelete<APIResponse<null>>(`/posts/${postId}/comments/${commentId}`),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ["comments", variables.postId],
      });
      queryClient.invalidateQueries({ queryKey: ["post", variables.postId] });
    },
  });
}
