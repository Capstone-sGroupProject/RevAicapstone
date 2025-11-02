package com.revai.tests.pages;

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import java.time.Duration;

public class SignUpPage {
    private WebDriver driver;
    private WebDriverWait wait;

    // Navigation elements
    @FindBy(css = "a[href*='signup'], a[href*='SignUp']")
    private WebElement signUpLink;

    // Form fields
    @FindBy(css = "input[type='text'][placeholder*='username']")
    private WebElement usernameField;

    @FindBy(css = "input[type='email']")
    private WebElement emailField;

    @FindBy(css = "input[type='password']")
    private WebElement passwordField;

    @FindBy(css = "button[type='submit']")
    private WebElement submitButton;

    // Messages
    @FindBy(css = ".text-red-500")
    private WebElement errorMessage;

    @FindBy(css = ".text-green-600") // Changed to match your actual success message class
    private WebElement successMessage;

    public SignUpPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        PageFactory.initElements(driver, this);
    }

    public void navigateToHomePage() {
        System.out.println("Navigating to homepage");
        driver.get("http://localhost:5173");
        sleep(2000); // 2 second delay
        wait.until(ExpectedConditions.elementToBeClickable(signUpLink));
    }

    private void sleep(long milliseconds) {
        try {
            Thread.sleep(milliseconds);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    public void clickSignUpLink() {
        System.out.println("Clicking Sign Up link from homepage");
        wait.until(ExpectedConditions.elementToBeClickable(signUpLink));
        sleep(2000); // 2 second delay
        signUpLink.click();
        wait.until(ExpectedConditions.visibilityOf(usernameField));
    }

    public void fillSignUpForm(String username, String email, String password) {
        System.out.println("Filling sign up form with:");
        System.out.println("Username: " + username);
        System.out.println("Email: " + email);
        System.out.println("Password: " + password);

        wait.until(ExpectedConditions.elementToBeClickable(usernameField));
        usernameField.clear();
        sleep(2000); // 2 second delay
        usernameField.sendKeys(username);

        wait.until(ExpectedConditions.elementToBeClickable(emailField));
        emailField.clear();
        sleep(2000); // 2 second delay
        emailField.sendKeys(email);

        wait.until(ExpectedConditions.elementToBeClickable(passwordField));
        passwordField.clear();
        sleep(2000); // 2 second delay
        passwordField.sendKeys(password);
    }

    public void submitForm() {
        System.out.println("Submitting sign up form");
        wait.until(ExpectedConditions.elementToBeClickable(submitButton));
        sleep(2000); // 2 second delay
        submitButton.click();
    }

    public String getErrorMessage() {
        try {
            wait.until(ExpectedConditions.visibilityOf(errorMessage));
            String message = errorMessage.getText();
            System.out.println("Error message received: " + message);
            return message;
        } catch (Exception e) {
            System.out.println("No error message found");
            return "";
        }
    }

    public String getSuccessMessage() {
        try {
            wait.until(ExpectedConditions.visibilityOf(successMessage));
            String message = successMessage.getText();
            System.out.println("Success message received: " + message);
            return message;
        } catch (Exception e) {
            System.out.println("No success message found");
            return "";
        }
    }

    public boolean isRedirectedToDashboard() {
        System.out.println("Checking for dashboard redirect");
        try {
            wait.until(ExpectedConditions.urlContains("/dashboard"));
            String currentUrl = driver.getCurrentUrl();
            System.out.println("Current URL: " + currentUrl);
            return currentUrl.contains("/dashboard");
        } catch (Exception e) {
            System.out.println("Not redirected to dashboard");
            return false;
        }
    }

    public void waitForFormToBeInteractive() {
        wait.until(ExpectedConditions.and(
            ExpectedConditions.elementToBeClickable(usernameField),
            ExpectedConditions.elementToBeClickable(emailField),
            ExpectedConditions.elementToBeClickable(passwordField),
            ExpectedConditions.elementToBeClickable(submitButton)
        ));
    }
}