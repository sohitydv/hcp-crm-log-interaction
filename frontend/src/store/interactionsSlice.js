import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import * as api from '../api'

export const loadInteractions = createAsyncThunk(
  'interactions/load',
  async () => {
    const res = await api.fetchInteractions()
    return res.data
  }
)

export const submitInteraction = createAsyncThunk(
  'interactions/submit',
  async (formData) => {
    const res = await api.createInteraction(formData)
    return res.data
  }
)

export const editInteraction = createAsyncThunk(
  'interactions/edit',
  async ({ id, data }) => {
    const res = await api.updateInteraction(id, data)
    return res.data
  }
)

const interactionsSlice = createSlice({
  name: 'interactions',
  initialState: {
    items: [],
    status: 'idle', // idle | loading | succeeded | failed
    error: null,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(loadInteractions.pending, (state) => {
        state.status = 'loading'
      })
      .addCase(loadInteractions.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.items = action.payload
      })
      .addCase(loadInteractions.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.items.unshift(action.payload)
      })
      .addCase(editInteraction.fulfilled, (state, action) => {
        const idx = state.items.findIndex((i) => i.id === action.payload.id)
        if (idx !== -1) state.items[idx] = action.payload
      })
  },
})

export default interactionsSlice.reducer
