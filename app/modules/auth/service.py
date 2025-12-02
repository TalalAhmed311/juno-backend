# from app.core.supabase import supabase
# from app.modules.auth.schemas import UserRegister, UserLogin, TokenResponse
# from typing import Optional # Keep this for robustness, though not strictly required here


# class AuthService:
    
#     async def _handle_sign_in(self, email: str, password: str) -> TokenResponse:
#         """Internal helper to sign in and return tokens, handling errors cleanly."""
        
#         # Use a dictionary to standardize error messages regardless of the underlying exception type
#         standardized_error: Optional[str] = None

#         try:
#             auth_response = supabase.auth.sign_in_with_password({
#                 "email": email,
#                 "password": password
#             })
            
#             # Check for a session (This is the definitive check for successful login)
#             if auth_response.session is None:
#                 # If the session is None, it means the login attempt failed cleanly (e.g., bad credentials)
#                 # We raise an exception which will be caught below.
#                 raise Exception("Authentication failed. Invalid email or password.")

#             # Return the definitive token response
#             session = auth_response.session
#             return TokenResponse(
#                 access_token=session.access_token,
#                 refresh_token=session.refresh_token,
#                 expires_in=session.expires_in
#             )

#         except Exception as e:
#             # Catch all exceptions (network, client-side, or wrapped API errors)
#             error_message = str(e)
            
#             # 1. Cleanly handle common Supabase error messages without specific class import
#             if "Invalid login credentials" in error_message or "Authentication failed" in error_message:
#                 standardized_error = "Invalid email or password."
#             elif "Failed to fetch" in error_message or "getaddrinfo failed" in error_message:
#                 standardized_error = "Service unavailable. Check your connection or API configuration."
#             else:
#                 # Log the detailed error but return a generic, non-technical message to the user
#                 print(f"DEBUG: Unhandled Sign-in Exception: {error_message}")
#                 standardized_error = "An unexpected authentication error occurred."

#             # Re-raise the exception with the clean, standardized message
#             raise Exception(standardized_error)


#     async def register_user(self, user_data: UserRegister) -> TokenResponse:
#         """Registers a new user or signs in if the user already exists."""
        
#         # 1. Attempt Sign Up to create the user if they don't exist.
#         try:
#             supabase.auth.sign_up({
#                 "email": user_data.email,
#                 "password": user_data.password
#             })
            
#         except Exception as e:
#             error_message = str(e)
            
#             # 2. Check for the "User already exists" scenario.
#             if "User already exists" in error_message or "Email rate limit exceeded" in error_message:
#                 # This is a handled case; we proceed to sign_in below.
#                 pass 
#             else:
#                 # Re-raise for fatal registration errors (e.g., password too weak)
#                 raise Exception(f"Registration failed: {error_message}")
        
#         # 3. Explicitly sign in to retrieve the consistent session (token).
#         # This handles both the newly created user and the pre-existing user.
#         return await self._handle_sign_in(user_data.email, user_data.password)


#     async def login_user(self, credentials: UserLogin) -> TokenResponse:
#         """Logs in an existing user."""
#         return await self._handle_sign_in(credentials.email, credentials.password)


from app.core.supabase import supabase
from app.modules.auth.schemas import UserRegister, UserLogin, TokenResponse
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class AuthService:

    async def _clean_error(self, error: Exception) -> str:
        msg = str(error)

        if "Invalid login credentials" in msg:
            return "Invalid email or password."

        if "Email rate limit" in msg:
            return "Too many signup attempts. Try again later."

        if "User already registered" in msg or "User already exists" in msg:
            return "User already exists."

        if "Password should be" in msg:
            return "Password is too weak. Use at least 6 characters."

        if "Email not confirmed" in msg:
            return "Email not verified. Please check your inbox."

        if "Failed to fetch" in msg or "getaddrinfo" in msg:
            return "Supabase connection error. Check API URL or network."

        logger.error(f"Unhandled Supabase error: {msg}")
        return "Unexpected authentication error."

    # ============================================
    # REGISTER USER
    # ============================================
    async def register_user(self, user_data: UserRegister) -> TokenResponse:
        try:
            auth_response = supabase.auth.sign_up({
                "email": user_data.email,
                "password": user_data.password
            })

            # Supabase may return user but no session (email confirmation enabled)
            if auth_response.user is None:
                raise Exception("User creation failed.")

        except Exception as e:
            clean_msg = await self._clean_error(e)

            # If user exists → try login instead of failing
            if clean_msg == "User already exists.":
                return await self.login_user(
                    UserLogin(
                        email=user_data.email,
                        password=user_data.password
                    )
                )

            raise Exception(clean_msg)

        # Always sign-in after sign-up to fetch tokens (regardless of email-confirmation setting)
        return await self.login_user(
            UserLogin(
                email=user_data.email,
                password=user_data.password
            )
        )

    # ============================================
    # LOGIN USER
    # ============================================
    async def login_user(self, credentials: UserLogin) -> TokenResponse:
        try:
            auth_response = supabase.auth.sign_in_with_password({
                "email": credentials.email,
                "password": credentials.password
            })

            if auth_response.session is None:
                raise Exception("Invalid email or password.")

            session = auth_response.session

            return TokenResponse(
                access_token=session.access_token,
                refresh_token=session.refresh_token,
                expires_in=session.expires_in
            )

        except Exception as e:
            clean_msg = await self._clean_error(e)
            raise Exception(clean_msg)
