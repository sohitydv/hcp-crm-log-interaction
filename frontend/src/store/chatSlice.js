import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import * as api from '../api'

export const sendMessage = createAsyncThunk(
  'chat/send',
  async (message) => {
    const res = await api.sendChatMessage(message)
    return { userMessage: message, ...res.data }
  }
)

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [], // { role: 'user' | 'assistant', text: string, toolUsed?: string }
    status: 'idle',
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state, action) => {
        state.status = 'loading'
        state.messages.push({ role: 'user', text: action.meta.arg })
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.messages.push({
          role: 'assistant',
          text: action.payload.reply,
          toolUsed: action.payload.tool_used,
        })
      })
      .addCase(sendMessage.rejected, (state) => {
        state.status = 'failed'
        state.messages.push({
          role: 'assistant',
          text: 'Sorry, something went wrong reaching the assistant.',
        })
      })
  },
})

export default chatSlice.reducer
