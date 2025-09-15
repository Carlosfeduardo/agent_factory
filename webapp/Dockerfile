FROM nginx:alpine

# Remove default configs
RUN rm -rf /etc/nginx/conf.d/*

# Copy our complete nginx config
COPY nginx.conf /etc/nginx/nginx.conf

# Copy static files
COPY build/ /usr/share/nginx/html/

# Expose port 80
EXPOSE 80

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
