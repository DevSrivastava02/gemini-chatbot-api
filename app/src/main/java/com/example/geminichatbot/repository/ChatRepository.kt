package com.example.geminichatbot.repository

import android.util.Log
import com.example.geminichatbot.data.models.ChatMessage
import com.example.geminichatbot.data.models.ChatRequest
import com.example.geminichatbot.network.ChatApiService
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

class ChatRepository {
    private val apiService: ChatApiService

    companion object {
        private const val BASE_URL = "http://10.0.2.2:5000/" // For Android emulator
        // Use "http://192.168.x.x:5000/" for real device (replace with your IP)
        private const val TAG = "ChatRepository"
    }

    init {
        val retrofit = Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()

        apiService = retrofit.create(ChatApiService::class.java)
    }

    suspend fun sendMessage(message: String, userId: String): Result<String> {
        return withContext(Dispatchers.IO) {
            try {
                val request = ChatRequest(message, userId)
                val response = apiService.sendMessage(request)

                if (response.isSuccessful) {
                    val body = response.body()
                    if (body?.success == true && body.response != null) {
                        Result.success(body.response)
                    } else {
                        Result.failure(Exception(body?.error ?: "Unknown error"))
                    }
                } else {
                    Result.failure(Exception("HTTP ${response.code()}: ${response.message()}"))
                }
            } catch (e: Exception) {
                Log.e(TAG, "Error sending message", e)
                Result.failure(e)
            }
        }
    }

    suspend fun getHistory(userId: String): Result<List<ChatMessage>> {
        return withContext(Dispatchers.IO) {
            try {
                val response = apiService.getHistory(userId)

                if (response.isSuccessful) {
                    val body = response.body()
                    if (body?.success == true && body.history != null) {
                        val messages = body.history.map { historyMsg ->
                            ChatMessage(
                                message = historyMsg.content,
                                isUser = historyMsg.role == "user"
                            )
                        }
                        Result.success(messages)
                    } else {
                        Result.failure(Exception(body?.error ?: "Failed to get history"))
                    }
                } else {
                    Result.failure(Exception("HTTP ${response.code()}"))
                }
            } catch (e: Exception) {
                Log.e(TAG, "Error getting history", e)
                Result.failure(e)
            }
        }
    }

    suspend fun clearHistory(userId: String): Result<String> {
        return withContext(Dispatchers.IO) {
            try {
                val response = apiService.clearHistory(userId)

                if (response.isSuccessful) {
                    Result.success("History cleared")
                } else {
                    Result.failure(Exception("Failed to clear history"))
                }
            } catch (e: Exception) {
                Log.e(TAG, "Error clearing history", e)
                Result.failure(e)
            }
        }
    }
}