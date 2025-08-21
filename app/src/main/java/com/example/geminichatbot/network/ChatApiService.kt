package com.example.geminichatbot.network

import com.example.geminichatbot.data.models.ChatRequest
import com.example.geminichatbot.data.models.ChatResponse
import com.example.geminichatbot.data.models.HistoryResponse
import retrofit2.Response
import retrofit2.http.*

interface ChatApiService {
    @POST("chat")
    suspend fun sendMessage(@Body request: ChatRequest): Response<ChatResponse>

    @GET("history/{user_id}")
    suspend fun getHistory(@Path("user_id") userId: String): Response<HistoryResponse>

    @DELETE("clear/{user_id}")
    suspend fun clearHistory(@Path("user_id") userId: String): Response<ChatResponse>

    @GET("/")
    suspend fun healthCheck(): Response<Map<String, Any>>
}