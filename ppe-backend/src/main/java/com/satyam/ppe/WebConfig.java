package com.satyam.ppe;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        // Use forward slashes (/) and keep the trailing slash!
        registry.addResourceHandler("/violations/**")
                .addResourceLocations("file:C:/Users/DELL/PycharmProjects/PPE Project/violations/");
    }
}