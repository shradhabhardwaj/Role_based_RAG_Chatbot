import streamlit as st
import requests
import json

#--- Configuration ---
# Set the base URL of your FastAPI backend.
# If you are running both frontend and backend on your local machine, this is the default.
BACKEND_URL="http://localhost:8000"

#---page and session state setup---
st.set_page_config(page_title="FinSolve AI Chatbot", page_icon="🤖")

#---initialise the session state variables if they do not exists--

if 'logged_in' not in st.session_state:
 st.session_state.logged_in=False
if 'access_token' not in st.session_state:
 st.session_state.access_token=""
if 'role' not in st.session_state:
 st.session_state.role=""
if 'messages' not in st.session_state:
 st.session_state.message=[]


#---Authentication function---
def login(username, password):

#send login request to backend and handle reponse.
    try:
        reponse=requests.post(f"{BACKEND_URL}/login", auth=(username,password))
        if reponse.status_code==200:

            token_data=reponse.json()
            st.session_state.logged_in=True
            st.session_state.access_token=token_data['access_token']
            st.session_state.role=token_data['role']
            st.session_state.messages=[
            {
                'role':'ássistant',
                'content':f'Welcoem, {st.session_state.role}! How can i help you today!'
            }] 
            st.rerun()  #rerun the script to show the chat inteface
        else:
            st.error("Login failed. Please check your username and password")
    except Exception as e:
        st.error(f"An error occured {e}") 

def logout():
   #Reset the session state to log out the user.
   st.session_state.logged_in=False
   st.session_state.access_token=""
   st.session_state.role=""
   st.session_state.messages=[]
   st.rerun()

#---main application logic---
st.title("🤖 FinSolve AI Assistant")   

#-----LOGIN INTERFACE-----
if not st.session_state.logged_in:
   st.header("Login")
   with st.form("login_form"):
      username=st.text_input("Username")
      password=st.text_input("Password", type="password")
      submitted=st.form_submit_button("Login")
      if submitted:
         login(username=username, password=password)

#------CHAT INTERFACE-----         
else:
   st.sidebar.write(f"Logged in as: **{st.session_state.role}**")
   st.sidebar.button("Logout", on_click=logout)

   #display the existing chat message.
   for message in st.session_state.messages:
      with st.chat_message(message["role"]):
         st.markdown(message["content"])
    
    #handle new user inputs
   if prompt:=st.chat_input("Ask me anything about FinSolve..."):
       #add user message to chat history and display it.
       st.session_state.messages.append({"role":"user", "content":prompt})
       with st.chat_message("user"):
          st.markdown(prompt)

          with st.chat_message("assistant"):
            with st.spinner("Thinking...."):
                try:
                    header={"token":st.session_state.access_token}
                    response=requests.post(
                                            f"{BACKEND_URL}/chat",
                                            headers=header,
                                            json={"query":prompt}
                   )
                    if response.status_code == 200:
                        backend_response = response.json()
                        # 1. Get the AI's text response. This MUST be a string.
                        ai_response_text = backend_response.get("response", "Sorry, I encountered an issue processing the response.")
                        # 2. Get the list of source documents.
                        sources = backend_response.get("sources", [])
                        # 3. Combine them correctly into the final display message.
                        final_display_message = ai_response_text
                        if sources:
                            sources_text="\n\n*Sources:* \n"+"\n".join([f"- {source} " for source in sources ])
                            final_display_message += sources_text
                        # 4. Display the final combined message and save it to history.
                        st.markdown(final_display_message)
                        st.session_state.messages.append({"role": "assistant", "content": final_display_message})
                   
                    elif response.status_code == 401:
                        st.error("Authentication error. Your session may have expired. Please logout and login again. ")
                        st.session_state.messages.append({"role":"assistant", "content": "Session expired. Please re-login"})
                    else:
                        st.error(f"Error from server : {response.text}")
                        st.session_state.messages.append({"role":"assistant","content":f"Sorry an error occured: {response.status_code}"})
                except requests.exceptions.RequestException as e:
                    st.error(f"Could not connect to backend: {e}")
                    st.session_state.messages.append({"role":"assistant",
                                                  "content":"Sorry, could not connect to server" })
                      
                                                     



