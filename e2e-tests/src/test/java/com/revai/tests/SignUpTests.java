package com.revai.tests;

import com.revai.tests.pages.SignUpPage;
import org.testng.Assert;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;

public class SignUpTests extends TestBase {
    private SignUpPage signUpPage;

    @BeforeMethod
    public void setupTest() {
        signUpPage = new SignUpPage(driver);
        signUpPage.navigateToHomePage();
        signUpPage.clickSignUpLink();
        signUpPage.waitForFormToBeInteractive();
    }

    @Test(description = "Verify navigation to Sign Up page from homepage")
    public void testNavigationToSignUp() {
        System.out.println("Testing navigation to Sign Up page");
        Assert.assertTrue(driver.getCurrentUrl().contains("/signup"), 
            "Not redirected to sign up page");
    }

    @Test(description = "Test sign up validation with empty fields")
    public void testSignUpValidationEmptyFields() {
        System.out.println("Testing sign up with empty fields");
        
        // Submit without entering any data
        signUpPage.submitForm();
        
        // Verify validation message
        String errorMessage = signUpPage.getErrorMessage();
        Assert.assertFalse(errorMessage.isEmpty(), "No error message displayed for empty fields");
        Assert.assertTrue(errorMessage.toLowerCase().contains("required") || 
                        errorMessage.toLowerCase().contains("fill") || 
                        errorMessage.toLowerCase().contains("empty"), 
            "Expected validation message for empty fields not found");
    }

    @Test(description = "Test sign up validation with invalid email format")
    public void testSignUpValidationInvalidEmail() {
        System.out.println("Testing sign up with invalid email format");
        
        // Fill form with invalid email
        signUpPage.fillSignUpForm(
            "testuser",
            "invalid-email-format",
            "StrongPass123!"
        );
        signUpPage.submitForm();
        
        // Verify validation message
        String errorMessage = signUpPage.getErrorMessage();
        Assert.assertFalse(errorMessage.isEmpty(), "No error message displayed for invalid email");
        Assert.assertTrue(errorMessage.toLowerCase().contains("email") && 
                        errorMessage.toLowerCase().contains("valid"), 
            "Expected validation message for invalid email not found");
    }

    @Test(description = "Test sign up validation with weak password")
    public void testSignUpValidationWeakPassword() {
        System.out.println("Testing sign up with weak password");
        
        // Fill form with weak password
        signUpPage.fillSignUpForm(
            "testuser",
            "test@example.com",
            "weak"
        );
        signUpPage.submitForm();
        
        // Verify validation message
        String errorMessage = signUpPage.getErrorMessage();
        Assert.assertFalse(errorMessage.isEmpty(), "No error message displayed for weak password");
        Assert.assertTrue(errorMessage.toLowerCase().contains("password") && 
                        (errorMessage.toLowerCase().contains("weak") || 
                         errorMessage.toLowerCase().contains("strong") || 
                         errorMessage.toLowerCase().contains("requirements")), 
            "Expected validation message for weak password not found");
    }

    @Test(description = "Test successful sign up with valid data")
    public void testSuccessfulSignUp() {
        System.out.println("Testing sign up with valid credentials");
        
        // Fill form with valid data
        signUpPage.fillSignUpForm(
            "validuser" + System.currentTimeMillis(), // Add timestamp for uniqueness
            "valid" + System.currentTimeMillis() + "@example.com",
            "StrongPassword123!"
        );
        signUpPage.submitForm();
        
        // Verify successful signup (either by success message or dashboard redirect)
        String successMessage = signUpPage.getSuccessMessage();
        boolean isDashboardRedirect = signUpPage.isRedirectedToDashboard();
        
        Assert.assertTrue(
            !successMessage.isEmpty() || isDashboardRedirect,
            "Sign up was not successful - no success message or dashboard redirect found"
        );
    }
}
