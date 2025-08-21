package com.example.geminichatbot.data.models

data class ChatResponse(
    val success: Boolean,
    val response: String? = null,
    val error: String? = null,
    val user_id: String? = null
)