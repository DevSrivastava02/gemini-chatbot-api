package com.example.geminichatbot.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.geminichatbot.data.models.ChatMessage
import com.example.geminichatbot.repository.ChatRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import java.util.UUID

class ChatViewModel : ViewModel() {
    private val repository = ChatRepository()
    private val userId = UUID.randomUUID().toString() // Unique user ID for this session

    private val _messages = MutableStateFlow<List<ChatMessage>>(emptyList())
    val messages: StateFlow<List<ChatMessage>> = _messages.asStateFlow()

    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading.asStateFlow()

    private val _error = MutableStateFlow<String?>(null)
    val error: StateFlow<String?> = _error.asStateFlow()

    init {
        loadHistory()
    }

    fun sendMessage(message: String) {
        if (message.isBlank()) return

        // Add user message immediately
        val userMessage = ChatMessage(message = message, isUser = true)
        _messages.value = _messages.value + userMessage

        viewModelScope.launch {
            _isLoading.value = true
            _error.value = null

            repository.sendMessage(message, userId)
                .onSuccess { response ->
                    val botMessage = ChatMessage(message = response, isUser = false)
                    _messages.value = _messages.value + botMessage
                }
                .onFailure { exception ->
                    _error.value = exception.message
                    // Remove the user message if API call failed
                    _messages.value = _messages.value.dropLast(1)
                }

            _isLoading.value = false
        }
    }

    private fun loadHistory() {
        viewModelScope.launch {
            repository.getHistory(userId)
                .onSuccess { history ->
                    _messages.value = history
                }
                .onFailure { exception ->
                    _error.value = exception.message
                }
        }
    }

    fun clearChat() {
        viewModelScope.launch {
            repository.clearHistory(userId)
                .onSuccess {
                    _messages.value = emptyList()
                }
                .onFailure { exception ->
                    _error.value = exception.message
                }
        }
    }

    fun clearError() {
        _error.value = null
    }
}