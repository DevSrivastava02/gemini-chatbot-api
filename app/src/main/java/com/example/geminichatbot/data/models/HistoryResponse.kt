package com.example.geminichatbot.data.models

data class HistoryResponse(
    val success: Boolean,
    val user_id: String? = null,
    val history: List<HistoryMessage>? = null,
    val message_count: Int? = null,
    val error: String? = null
)

data class HistoryMessage(
    val role: String,
    val content: String
)