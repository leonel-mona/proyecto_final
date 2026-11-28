import customtkinter as ctk
from tkinter import messagebox
from frontend.services.sale_service import SaleService
from frontend.services.customer_service import CustomerService
from frontend.services.product_service import ProductService
from frontend.config import COLORS

class SaleView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self.cart_items = []
        self.customers_data = {}
        self.products_data = {}

        # Columna Izquierda: Generar Venta
        self.checkout_frame = ctk.CTkFrame(self, corner_radius=10)
        self.checkout_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(self.checkout_frame, text="Nueva Venta", font=ctk.CTkFont(size=18, weight="bold")).pack(padx=20, pady=(20, 15))

         # Columna Cliente:  
        self.customer_frame = ctk.CTkFrame(self.checkout_frame, corner_radius=10) 
        self.customer_frame.pack(fill="x", padx=15, pady=8)
        self.customer_frame.grid_columnconfigure(0, weight=1)
        
        self.cb_customers = ctk.CTkEntry(self.customer_frame, placeholder_text="Ingresar nombre")
        self.cb_customers.grid(row=0, column=0, sticky="ew", padx=(10, 5), pady=10)
        self.cb_customers.bind("<Return>", lambda event: self.search_customer())
        
        self.btn_search_cust = ctk.CTkButton(self.customer_frame, command=self.search_customer, text= "Buscar" ) 
        self.btn_search_cust.grid(row=0, column=1, padx=(5, 10), pady=10)
        
        self.cust_output = ctk.CTkLabel(self.customer_frame, text="", font=ctk.CTkFont(size=12, weight="bold") ) 
        self.cust_output.grid(row=1, column=0, columnspan=2, sticky="w", padx=10, pady=5)
        
        # Columna Producto:  
        self.product_frame = ctk.CTkFrame(self.checkout_frame, corner_radius=10)
        self.product_frame.pack(fill="x", padx=15, pady=8)
        self.product_frame.grid_columnconfigure(0, weight=1)

        self.cb_products = ctk.CTkEntry(self.product_frame, placeholder_text="Ingresar producto")
        self.cb_products.grid(row=0, column=0, sticky="ew", padx=(10, 5), pady=10)
        self.cb_products.bind("<Return>", lambda event: self.search_product())
        
        self.btn_search_prod = ctk.CTkButton(self.product_frame,command=self.search_product, text= "Buscar" )
        self.btn_search_prod.grid(row=0, column=1, padx=(5, 10), pady=10)
        
        self.matches_frame = ctk.CTkFrame( self.product_frame, fg_color="transparent")
        self.matches_frame.grid( row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=5)
        self.matches_frame.grid_remove() #oculto asi no ocupa espacio
        
        self.prod_output = ctk.CTkLabel(self.product_frame, text="", font=ctk.CTkFont(size=12, weight="bold") ) 
        self.prod_output.grid(row=1, column=0, columnspan=2, sticky="w", padx=10, pady=5)

        self.txt_qty = ctk.CTkEntry(self.checkout_frame, placeholder_text="Cantidad")
        self.txt_qty.pack(padx=20, pady=8, fill="x")

        btn_add = ctk.CTkButton(self.checkout_frame, text="Agregar al Carrito", command=self.add_to_cart, fg_color=COLORS["info"])
        btn_add.pack(padx=20, pady=8, fill="x")

        self.cart_box = ctk.CTkTextbox(self.checkout_frame, height=120)
        self.cart_box.pack(padx=20, pady=8, fill="x")

        self.lbl_total = ctk.CTkLabel(self.checkout_frame, text="Total: $0.00", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_total.pack(padx=20, pady=8)

        btn_process = ctk.CTkButton(self.checkout_frame, text="Confirmar Venta", command=self.process_sale, fg_color=COLORS["success"])
        btn_process.pack(padx=20, pady=(5, 15), fill="x") 

        # Columna Derecha: Historial y Detalles
        self.history_frame = ctk.CTkFrame(self, corner_radius=10)
        self.history_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        ctk.CTkLabel(self.history_frame, text="Registro de Ventas", font=ctk.CTkFont(size=20, weight="bold")).pack(anchor="w", padx=15, pady=15)
        self.scroll = ctk.CTkScrollableFrame(self.history_frame)
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.load_data()
        self.load_sales_history()

    def search_customer(self): 
        customers = self.cb_customers.get().strip() 
        if not customers:
            self.cust_output.configure(text="Err: texto vacio", text_color=COLORS["status_err"]) 
            return  
        
        for cust in self.customers_data:  
            if  customers.lower() in cust.lower():
                self.cb_customers.set(cust)
                self.cust_output.configure(text_color=COLORS["success"])
                self.cust_output.configure(text="cliente: "+cust+ " seleccionado")
                return  
                 
        self.cust_output.configure(text_color=COLORS["status_err"])
        self.cust_output.configure(text="Err: cliente no encontrado")  
       
    def search_product(self):
        product = self.cb_products.get().strip()

        for widget in self.matches_frame.winfo_children():
            widget.destroy()
       
        if not product:
            self.prod_output.configure( text="Err: ingrese un producto", text_color=COLORS["status_err"] )
            return

        coincidencias = []

        for p in self.products_data: # recorro
            if product.lower() in p.lower(): # si coinciden
                coincidencias.append(p) # agrego
        
        # Casos base
        if len(coincidencias) == 0:
            self.prod_output.configure( text="Err: producto no encontrado", text_color=COLORS["status_err"])
            self.matches_frame.grid_remove() #Oculto opciones
            return

        if len(coincidencias) == 1:
            self.select_product(coincidencias[0])
            self.prod_output.configure( text=f"{(coincidencias[0])} seleccionado", text_color=COLORS["success"])
            return
        
        #Se muestra contenedor de opciones
        self.matches_frame.grid()  
        
        #Creacion botones para coincidencias
        for coincidencia in coincidencias:
            btn = ctk.CTkButton( self.matches_frame, text=coincidencia, command=lambda c=coincidencia: self.select_product(c) ) # cada boton tiene su propio select_prod con coincidencia correspondiente
            btn.pack(fill="x", pady=3)
        
        self.prod_output.configure( text=f"{len(coincidencias)} coincidencias", text_color=COLORS["success"])
        
    def select_product(self, eleccion):
        self.cb_products.delete(0, "end") #Limpia
        self.cb_products.insert(0, eleccion) #Ingresa la eleccion
        self.matches_frame.grid_remove() #Oculto opciones
        self.prod_output.configure( text=f"{eleccion} seleccionado", text_color=COLORS["success"])
        
        
    def load_data(self):
        # 1. Cargar Clientes
        customers, err = CustomerService.get_all()
      
        if customers:
            self.customers_data = {f"#{c['id']} - {c['name']} - {c['email']}": c["id"] for c in customers}  
        else:
            self.customers_data = {}
            self.cust_output.configure(text_color=COLORS["status_err"])
            self.cust_output.configure(text="Sin clientes registrados") 

        # 2. Cargar Productos
        prods, err = ProductService.get_all()
        if prods:
            self.products_data = {
                f"#{p['id']} {p['name']} (${p['price']})": {
                    "id": p["id"], 
                    "price": p["price"], 
                    "name": p["name"]
                } for p in prods
            } 
        else:
            self.products_data = {}
            self.prod_output.configure(text_color=COLORS["status_err"])
            self.prod_output.configure(text="Sin stock / productos") 
            
    def add_to_cart(self):
        selected_prod = self.cb_products.get()
        qty_str = self.txt_qty.get().strip()

        if selected_prod not in self.products_data or not qty_str.isdigit():
            messagebox.showwarning("Atención", "Seleccioná un producto y una cantidad válida")
            return

        qty = int(qty_str)
        if qty <= 0:
            return
         
        prod_info = self.products_data[selected_prod]
        subtotal = prod_info["price"] * qty
        self.cart_items.append({"product_id": prod_info["id"], "name": prod_info["name"], "quantity": qty, "price": prod_info["price"], "subtotal": subtotal})

        self.update_cart_display()
        self.txt_qty.delete(0, "end")

    def update_cart_display(self):
        self.cart_box.delete("1.0", "end")
        total = 0.0
        for item in self.cart_items:
            self.cart_box.insert("end", f"{item['name']} x{item['quantity']} = ${item['subtotal']:.2f}\n")
            total += item["subtotal"]
        self.lbl_total.configure(text=f"Total: ${total:.2f}")

    def process_sale(self):
        selected_cust = self.cb_customers.get()
        if selected_cust not in self.customers_data or not self.cart_items:
            messagebox.showwarning("Atención", "Debe seleccionar un cliente y tener productos en el carrito")
            return

        customer_id = self.customers_data[selected_cust]
        items_payload = [{"product_id": i["product_id"], "quantity": i["quantity"]} for i in self.cart_items]

        ok, err = SaleService.create_sale(customer_id, items_payload)
        if not ok:
            messagebox.showerror("Error", err)
            self.cart_items.clear() #Si falta stock ahora se limpia el carrito para cargar compra correctamente
            self.update_cart_display() 
            return

        messagebox.showinfo("Éxito", "Venta procesada con éxito")
        self.cart_items.clear()
        self.update_cart_display() 
        self.load_sales_history()

    def load_sales_history(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        sales, _ = SaleService.get_all()
        if not sales:
            return

        for s in sales:
            card = ctk.CTkFrame(self.scroll, corner_radius=8, fg_color=COLORS["bg_card"])
            card.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(card, text=f"Venta #{s['id']} | Cliente: {s['customer_name']} | Fecha: {s['date']} | Total: ${s['total']:.2f}", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=10, pady=(8, 4))

            details_text = " | ".join([f"{item['product_name']} (x{item['quantity']} a ${item['unit_price']:.2f})" for item in s["items"]])
            ctk.CTkLabel(card, text=f"Detalle: {details_text}", text_color=COLORS["muted_text"], font=ctk.CTkFont(size=12)).pack(anchor="w", padx=10, pady=(0, 8))

    def refresh(self):
        """Actualiza todos los datos de la vista al enfocarla.""" 
        self.load_sales_history()