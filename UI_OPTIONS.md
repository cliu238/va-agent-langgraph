# VA Agent - User Interface Options

This document explains how users can interact with the VA Agent through various UIs instead of running Python scripts.

## 🎯 Quick Comparison

| Option | Best For | Setup Difficulty | User-Friendliness |
|--------|----------|------------------|-------------------|
| **LangGraph Studio** | Development/Testing | ⭐ Easy | ⭐⭐⭐⭐ |
| **Streamlit** | Internal Tools | ⭐⭐ Medium | ⭐⭐⭐⭐⭐ |
| **Gradio** | Quick Demos | ⭐ Easy | ⭐⭐⭐⭐ |
| **React Web App** | Production | ⭐⭐⭐⭐ Advanced | ⭐⭐⭐⭐⭐ |

---

## 1. LangGraph Studio (Built-in UI)

**Perfect for:** Development, testing, and non-technical users exploring the agent.

### Setup

```bash
# Install CLI
pip install -U "langgraph-cli[inmem]"

# Start server (opens UI automatically)
langgraph dev
```

### Access
- **URL:** http://localhost:2024
- **Features:**
  - 🎨 Visual graph editor
  - 🔍 Step-by-step debugging
  - 📊 State inspection
  - 🧪 Test with custom inputs

### Screenshot Tour
1. Graph visualization shows agent workflow
2. Input panel for user queries
3. Output shows tool calls and responses
4. State inspector shows internal data

---

## 2. Streamlit Web UI

**Perfect for:** Internal tools, data science teams, rapid prototyping.

### Setup

```bash
# Install Streamlit
uv pip install streamlit

# Run the UI
streamlit run examples/streamlit_ui.py
```

### Access
- **URL:** http://localhost:8501
- **Features:**
  - 💬 Chat interface
  - 🎯 Quick action buttons
  - 📱 Mobile-friendly
  - 🎨 Clean, modern design

### Usage
1. Open browser to the URL
2. Use quick action buttons or type questions
3. Get real-time responses from the agent
4. View conversation history

---

## 3. Gradio Web UI

**Perfect for:** Quick demos, shareable links, simple deployment.

### Setup

```bash
# Install Gradio
uv pip install gradio

# Run the UI
python examples/gradio_ui.py
```

### Access
- **URL:** http://localhost:7860
- **Public Link:** Set `share=True` in gradio_ui.py for public URL

### Features
- 🌐 Optional public sharing link
- 🎤 Voice input support (optional)
- 📸 File uploads (extensible)
- 🔗 Easy embedding

---

## 4. React Web Application

**Perfect for:** Production deployments, custom branding, full control.

### Architecture

```
┌──────────────┐
│ React Client │ ──HTTP──> ┌──────────────────┐
│  (Browser)   │            │ LangGraph Server │
└──────────────┘            │   (Port 2024)    │
                            └──────────────────┘
```

### Setup

#### Step 1: Start LangGraph API Server

```bash
# Using langgraph.json configuration
langgraph dev
```

#### Step 2: Build React App

```bash
# In a new terminal
cd web-ui  # Your React project
npm install

# Install LangGraph SDK
npm install @langchain/langgraph-sdk

# Start development server
npm run dev
```

#### Step 3: Use the React Component

See `examples/web_ui_example.tsx` for full implementation.

### Key Features
- ⚡ Real-time streaming responses
- 🎨 Fully customizable UI
- 📱 Responsive design
- 🔐 Authentication support
- 🌐 Production-ready

---

## 🚀 Deployment Options

### Local Network Access

Make any UI accessible on your local network:

```bash
# Streamlit
streamlit run examples/streamlit_ui.py --server.address 0.0.0.0

# Gradio
# Set server_name="0.0.0.0" in gradio_ui.py

# React + LangGraph
langgraph dev --host 0.0.0.0
```

### Cloud Deployment

#### Option A: Streamlit Cloud (Free)
1. Push code to GitHub
2. Go to https://streamlit.io/cloud
3. Deploy `examples/streamlit_ui.py`
4. Share the public URL

#### Option B: Gradio Spaces (Free)
1. Create account at https://huggingface.co
2. Create new Space
3. Upload `examples/gradio_ui.py`
4. Get shareable link

#### Option C: LangGraph Cloud (Recommended for Production)
```bash
# Deploy to LangGraph Cloud
langgraph deploy --config langgraph.json
```

---

## 💡 Which UI Should I Use?

### For Quick Testing
→ **LangGraph Studio** (built-in, no extra code)

### For Internal Use by Team
→ **Streamlit** (beautiful, easy to customize)

### For Quick Demos/Sharing
→ **Gradio** (public links, minimal setup)

### For Production Web App
→ **React + LangGraph Platform** (full control, scalable)

---

## 🔧 Troubleshooting

### Issue: "ANTHROPIC_API_KEY not found"
**Solution:** Ensure `.env` file exists with your API key:
```bash
cp .env.example .env
# Edit .env and add your key
```

### Issue: Port already in use
**Solution:** Stop other services or change port:
```bash
# Streamlit
streamlit run examples/streamlit_ui.py --server.port 8502

# Gradio - edit gradio_ui.py and change server_port
```

### Issue: Can't access from other devices
**Solution:** Use `0.0.0.0` as host:
```bash
streamlit run examples/streamlit_ui.py --server.address 0.0.0.0
```

---

## 📚 Additional Resources

- [LangGraph Studio Docs](https://langchain-ai.github.io/langgraph/cloud/reference/cli/)
- [Streamlit Documentation](https://docs.streamlit.io)
- [Gradio Documentation](https://www.gradio.app/docs)
- [LangGraph React SDK](https://langchain-ai.github.io/langgraph/cloud/how-tos/generative_ui_react/)

---

## 🎓 Example Walkthrough

### Scenario: Non-Technical User Needs to Analyze Data

**Option 1: LangGraph Studio** (Easiest)
```bash
langgraph dev
# Opens browser automatically
# User clicks "Run" and types question
```

**Option 2: Streamlit** (Best UX)
```bash
streamlit run examples/streamlit_ui.py
# Share http://localhost:8501 with user
# User clicks quick action buttons
```

**Option 3: Gradio with Public Link** (Remote Access)
```python
# Edit gradio_ui.py: set share=True
demo.launch(share=True)
# Share the public https://xyz.gradio.live link
```

---

## 🔒 Security Considerations

- ⚠️ Don't expose APIs without authentication
- 🔐 Use environment variables for sensitive data
- 🌐 Public links expire after inactivity
- 🛡️ Consider adding rate limiting for production
