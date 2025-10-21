import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from src.encryption import EncryptionManager
from src.file_handler import FileHandler

class DraggableListbox(tk.Listbox):
    """A listbox that supports drag and drop to reorder items"""
    def __init__(self, master, **kwargs):
        tk.Listbox.__init__(self, master, **kwargs)
        self.bind('<Button-1>', self.select_item)
        self.bind('<B1-Motion>', self.drag_item)
        self.curIndex = None
    
    def select_item(self, event):
        """Select an item for dragging"""
        self.curIndex = self.nearest(event.y)
    
    def drag_item(self, event):
        """Drag the selected item to a new position"""
        new_index = self.nearest(event.y)
        if new_index != self.curIndex and 0 <= new_index < self.size():
            # Get the text of the current item
            text = self.get(self.curIndex)
            # Delete the current item
            self.delete(self.curIndex)
            # Insert the item at the new index
            self.insert(new_index, text)
            # Update the current index
            self.curIndex = new_index
            # Select the item at the new position
            self.selection_clear(0, tk.END)
            self.selection_set(new_index)
            self.activate(new_index)


class EncryptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Multi-Layer Encryption Tool")
        self.root.geometry("800x600")
        self.root.minsize(800, 600)
        
        self.encryption_manager = EncryptionManager()
        self.file_handler = FileHandler()
        
        # Set up the theme and style
        self.setup_style()
        
        # Create the main frame
        self.main_frame = ttk.Frame(self.root, padding=8)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create the header
        self.create_header()
        
        # Create the content frame (two columns)
        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.pack(fill=tk.BOTH, expand=True, pady=8)
        
        # Create the left column (encryption methods)
        self.left_column = ttk.Frame(self.content_frame, padding=8)
        self.left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Create the right column (file operations)
        self.right_column = ttk.Frame(self.content_frame, padding=8)
        self.right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Set up the encryption methods panel
        self.setup_encryption_methods()
        
        # Set up the file operations panel
        self.setup_file_operations()
        
        # Set up the footer
        self.create_footer()
        
        # Initialize history
        self.operation_history = []
        
        # Add a history section
        self.setup_history_section()
        
    def setup_style(self):
        """Set up the theme and style for the application"""
        # Configure a custom theme
        self.style = ttk.Style()
        
        # Define colors
        bg_color = "#1E1E2E"
        fg_color = "#CDD6F4"
        accent_color = "#89B4FA"
        secondary_color = "#F5C2E7"
        success_color = "#A6E3A1"
        warning_color = "#F9E2AF"
        error_color = "#F38BA8"
        
        # Configure the theme
        self.root.configure(bg=bg_color)
        self.style.configure("TFrame", background=bg_color)
        self.style.configure("TLabel", background=bg_color, foreground=fg_color)
        self.style.configure("TButton", background=accent_color, foreground=bg_color)
        self.style.map("TButton", 
                   background=[("active", secondary_color)],
                   foreground=[("active", bg_color)])
        
        # Header style
        self.style.configure("Header.TLabel", font=("Arial", 16, "bold"), foreground=accent_color)
        
        # Section header style
        self.style.configure("SectionHeader.TLabel", font=("Arial", 12, "bold"), foreground=secondary_color)
        
        # Success, warning, error styles
        self.style.configure("Success.TLabel", foreground=success_color)
        self.style.configure("Warning.TLabel", foreground=warning_color)
        self.style.configure("Error.TLabel", foreground=error_color)
        
        # Status bar style
        self.style.configure("StatusBar.TLabel", font=("Arial", 10), foreground=fg_color)
        
    def create_header(self):
        """Create the application header"""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 8))
        
        header_label = ttk.Label(header_frame, text="Multi-Layer Encryption Tool", style="Header.TLabel")
        header_label.pack(pady=8)
        
        description = ttk.Label(header_frame, 
                               text="Secure your files with three layers of encryption: Autokey, Caesar, and AES.",
                               wraplength=780)
        description.pack(pady=4)
        
    def create_footer(self):
        """Create the application footer"""
        footer_frame = ttk.Frame(self.main_frame)
        footer_frame.pack(fill=tk.X, pady=(8, 0))
        
        self.status_label = ttk.Label(footer_frame, text="Ready", style="StatusBar.TLabel")
        self.status_label.pack(side=tk.LEFT, padx=8)
        
    def setup_encryption_methods(self):
        """Set up the encryption methods panel"""
        # Create the encryption methods frame
        methods_frame = ttk.LabelFrame(self.left_column, text="Encryption Methods", padding=8)
        methods_frame.pack(fill=tk.BOTH, expand=True)
        
        # Autokey cipher
        autokey_frame = ttk.Frame(methods_frame, padding=4)
        autokey_frame.pack(fill=tk.X, pady=4)
        
        autokey_label = ttk.Label(autokey_frame, text="Autokey Cipher")
        autokey_label.pack(anchor=tk.W)
        
        autokey_key_frame = ttk.Frame(autokey_frame)
        autokey_key_frame.pack(fill=tk.X, pady=4)
        
        autokey_key_label = ttk.Label(autokey_key_frame, text="Key:")
        autokey_key_label.pack(side=tk.LEFT, padx=(0, 4))
        
        self.autokey_key_var = tk.StringVar()
        autokey_key_entry = ttk.Entry(autokey_key_frame, textvariable=self.autokey_key_var)
        autokey_key_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Caesar cipher
        caesar_frame = ttk.Frame(methods_frame, padding=4)
        caesar_frame.pack(fill=tk.X, pady=4)
        
        caesar_label = ttk.Label(caesar_frame, text="Caesar Cipher")
        caesar_label.pack(anchor=tk.W)
        
        caesar_shift_frame = ttk.Frame(caesar_frame)
        caesar_shift_frame.pack(fill=tk.X, pady=4)
        
        caesar_shift_label = ttk.Label(caesar_shift_frame, text="Shift:")
        caesar_shift_label.pack(side=tk.LEFT, padx=(0, 4))
        
        self.caesar_shift_var = tk.StringVar(value="3")
        caesar_shift_entry = ttk.Entry(caesar_shift_frame, textvariable=self.caesar_shift_var)
        caesar_shift_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # AES cipher
        aes_frame = ttk.Frame(methods_frame, padding=4)
        aes_frame.pack(fill=tk.X, pady=4)
        
        aes_label = ttk.Label(aes_frame, text="AES Encryption")
        aes_label.pack(anchor=tk.W)
        
        aes_key_frame = ttk.Frame(aes_frame)
        aes_key_frame.pack(fill=tk.X, pady=4)
        
        aes_key_label = ttk.Label(aes_key_frame, text="Key:")
        aes_key_label.pack(side=tk.LEFT, padx=(0, 4))
        
        self.aes_key_var = tk.StringVar()
        aes_key_entry = ttk.Entry(aes_key_frame, textvariable=self.aes_key_var, show="*")
        aes_key_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Encryption order
        order_frame = ttk.LabelFrame(methods_frame, text="Encryption Order", padding=8)
        order_frame.pack(fill=tk.BOTH, expand=True, pady=8)
        
        order_description = ttk.Label(order_frame, 
                                     text="Drag and drop to reorder the encryption methods.\nEncryption will be applied in order from top to bottom.\nDecryption will be applied in reverse order.")
        order_description.pack(anchor=tk.W, pady=4)
        
        self.order_listbox = DraggableListbox(order_frame, height=3, 
                                             selectbackground="#89B4FA", 
                                             selectforeground="#1E1E2E",
                                             font=("Arial", 11))
        self.order_listbox.pack(fill=tk.BOTH, expand=True, pady=4)
        
        # Add the encryption methods to the listbox
        self.order_listbox.insert(tk.END, "autokey")
        self.order_listbox.insert(tk.END, "caesar")
        self.order_listbox.insert(tk.END, "aes")
        
        # Apply settings button
        apply_button = ttk.Button(methods_frame, text="Apply Settings", command=self.apply_encryption_settings)
        apply_button.pack(fill=tk.X, pady=8)
        
    def setup_file_operations(self):
        """Set up the file operations panel"""
        # Create the file operations frame
        files_frame = ttk.LabelFrame(self.right_column, text="File Operations", padding=8)
        files_frame.pack(fill=tk.BOTH, expand=True)
        
        # File selection
        file_select_frame = ttk.Frame(files_frame, padding=4)
        file_select_frame.pack(fill=tk.X, pady=4)
        
        file_select_label = ttk.Label(file_select_frame, text="Select File:")
        file_select_label.pack(anchor=tk.W)
        
        file_select_button_frame = ttk.Frame(file_select_frame)
        file_select_button_frame.pack(fill=tk.X, pady=4)
        
        self.file_path_var = tk.StringVar()
        file_path_entry = ttk.Entry(file_select_button_frame, textvariable=self.file_path_var)
        file_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        
        browse_button = ttk.Button(file_select_button_frame, text="Browse", command=self.browse_file)
        browse_button.pack(side=tk.RIGHT)
        
        # Output file
        output_file_frame = ttk.Frame(files_frame, padding=4)
        output_file_frame.pack(fill=tk.X, pady=4)
        
        output_file_label = ttk.Label(output_file_frame, text="Output File:")
        output_file_label.pack(anchor=tk.W)
        
        output_file_entry_frame = ttk.Frame(output_file_frame)
        output_file_entry_frame.pack(fill=tk.X, pady=4)
        
        self.output_file_var = tk.StringVar()
        output_file_entry = ttk.Entry(output_file_entry_frame, textvariable=self.output_file_var)
        output_file_entry.pack(fill=tk.X, expand=True)
        
        # Preview section
        preview_frame = ttk.LabelFrame(files_frame, text="File Preview", padding=8)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=8)
        
        # Add a text widget for preview with scrollbar
        preview_scroll = ttk.Scrollbar(preview_frame)
        preview_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.preview_text = tk.Text(preview_frame, height=8, width=40, yscrollcommand=preview_scroll.set)
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        
        preview_scroll.config(command=self.preview_text.yview)
        
        # Encryption and decryption buttons
        buttons_frame = ttk.Frame(files_frame, padding=4)
        buttons_frame.pack(fill=tk.X, pady=8)
        
        encrypt_button = ttk.Button(buttons_frame, text="Encrypt File", command=self.encrypt_file)
        encrypt_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        
        decrypt_button = ttk.Button(buttons_frame, text="Decrypt File", command=self.decrypt_file)
        decrypt_button.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(4, 0))
        
    def setup_history_section(self):
        """Set up the history section"""
        history_frame = ttk.LabelFrame(self.main_frame, text="Operation History", padding=8)
        history_frame.pack(fill=tk.X, pady=(8, 0))
        
        # Add a text widget for history with scrollbar
        history_scroll = ttk.Scrollbar(history_frame)
        history_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_text = tk.Text(history_frame, height=4, width=40, yscrollcommand=history_scroll.set)
        self.history_text.pack(fill=tk.BOTH, expand=True)
        
        history_scroll.config(command=self.history_text.yview)
        
        # Configure tags for different types of operations
        self.history_text.tag_configure("encrypt", foreground="#A6E3A1")  # Green for encryption
        self.history_text.tag_configure("decrypt", foreground="#89B4FA")  # Blue for decryption
        self.history_text.tag_configure("error", foreground="#F38BA8")    # Red for errors
        
    def apply_encryption_settings(self):
        """Apply the encryption settings"""
        # Get the keys and shift values
        autokey_key = self.autokey_key_var.get()
        caesar_shift = self.caesar_shift_var.get()
        aes_key = self.aes_key_var.get()
        
        # Validate the inputs
        if not autokey_key:
            messagebox.showerror("Error", "Autokey key cannot be empty")
            return
        
        if not caesar_shift.isdigit():
            messagebox.showerror("Error", "Caesar shift must be a number")
            return
        
        if not aes_key:
            messagebox.showerror("Error", "AES key cannot be empty")
            return
        
        # Update the encryption manager
        self.encryption_manager.set_autokey(autokey_key)
        if not self.encryption_manager.set_caesar(caesar_shift):
            messagebox.showerror("Error", "Invalid Caesar shift value")
            return
        self.encryption_manager.set_aes(aes_key)
        
        # Update the status
        self.status_label.config(text="Encryption settings applied")
        
        # Log to history
        self.add_to_history("Applied encryption settings")
        
    def get_encryption_order(self):
        """Get the current encryption order from the listbox"""
        order = []
        for i in range(self.order_listbox.size()):
            order.append(self.order_listbox.get(i))
        return order
        
    def browse_file(self):
        """Open a file dialog to select a file"""
        file_path = filedialog.askopenfilename(
            initialdir=".",
            title="Select a file",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
        )
        
        if file_path:
            # Set the file path
            self.file_path_var.set(file_path)
            
            # Generate a default output filename
            filename = os.path.basename(file_path)
            self.output_file_var.set(self.file_handler.get_default_output_filename(filename, "encrypted"))
            
            # Load the file content for preview
            try:
                content = self.file_handler.read_file(file_path)
                self.preview_text.delete(1.0, tk.END)
                
                # Show a preview (limited to first 1000 characters)
                if len(content) > 1000:
                    self.preview_text.insert(tk.END, content[:1000] + "...(truncated)")
                else:
                    self.preview_text.insert(tk.END, content)
                
                self.status_label.config(text=f"Loaded file: {filename}")
                
            except IOError as e:
                messagebox.showerror("Error", str(e))
                self.add_to_history(f"Error loading file: {str(e)}", "error")
                
    def encrypt_file(self):
        """Encrypt the selected file"""
        # Check if a file is selected
        file_path = self.file_path_var.get()
        if not file_path:
            messagebox.showerror("Error", "Please select a file to encrypt")
            return
        
        # Check if an output file is specified
        output_file = self.output_file_var.get()
        if not output_file:
            messagebox.showerror("Error", "Please specify an output file")
            return
        
        # Get the encryption order
        encryption_order = self.get_encryption_order()
        
        try:
            # Read the file content
            content = self.file_handler.read_file(file_path)
            
            # Encrypt the content
            encrypted_content = self.encryption_manager.encrypt(content, encryption_order)
            
            # Write the encrypted content to the output file
            output_path = os.path.join(os.path.dirname(file_path), output_file)
            self.file_handler.write_file(output_path, encrypted_content)
            
            # Update the status
            self.status_label.config(text=f"File encrypted successfully: {output_file}")
            
            # Log to history
            order_str = " -> ".join(encryption_order)
            self.add_to_history(f"Encrypted {os.path.basename(file_path)} to {output_file} using {order_str}", "encrypt")
            
            # Show a success message
            messagebox.showinfo("Success", f"File encrypted successfully.\nOutput file: {output_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Encryption failed: {str(e)}")
            self.add_to_history(f"Encryption failed: {str(e)}", "error")
            
    def decrypt_file(self):
        """Decrypt the selected file"""
        # Check if a file is selected
        file_path = self.file_path_var.get()
        if not file_path:
            messagebox.showerror("Error", "Please select a file to decrypt")
            return
        
        # Check if an output file is specified
        output_file = self.output_file_var.get()
        if not output_file:
            messagebox.showerror("Error", "Please specify an output file")
            return
        
        # Get the encryption order (will be reversed for decryption)
        encryption_order = self.get_encryption_order()
        
        try:
            # Read the file content
            content = self.file_handler.read_file(file_path)
            
            # Decrypt the content
            decrypted_content = self.encryption_manager.decrypt(content, encryption_order)
            
            # Write the decrypted content to the output file
            output_path = os.path.join(os.path.dirname(file_path), output_file)
            self.file_handler.write_file(output_path, decrypted_content)
            
            # Update the status
            self.status_label.config(text=f"File decrypted successfully: {output_file}")
            
            # Log to history
            order_str = " <- ".join(reversed(encryption_order))
            self.add_to_history(f"Decrypted {os.path.basename(file_path)} to {output_file} using {order_str}", "decrypt")
            
            # Show a success message
            messagebox.showinfo("Success", f"File decrypted successfully.\nOutput file: {output_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Decryption failed: {str(e)}")
            self.add_to_history(f"Decryption failed: {str(e)}", "error")
            
    def add_to_history(self, message, tag=None):
        """Add a message to the operation history"""
        # Format timestamp
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        # Format the message with timestamp
        history_entry = f"[{timestamp}] {message}\n"
        
        # Insert the message at the end of the history text
        self.history_text.insert(tk.END, history_entry, tag)
        
        # Ensure the latest entry is visible
        self.history_text.see(tk.END)
        
        # Add to operation history list
        self.operation_history.append((timestamp, message, tag))