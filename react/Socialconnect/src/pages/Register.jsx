import React, { useState } from "react";
import { registerUser } from "../api";

function Register() {
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    first_name:"",
    last_name:"",
  });
  const [message, setMessage] = useState("");

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const data = await registerUser(form);

    if (data.id) {
      setMessage("✅ Registered successfully! Please check your email to verify.");
    } 
    else {
      setMessage("❌ " + (JSON.stringify(data) || "Registration failed"));
    }
  };

  return (
    <div>
      <h2>Register</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          name="username"
          placeholder="Username"
          value={form.username}
          onChange={handleChange}
          required
        />
        <br />
        <input
          type="email"
          name="email"
          placeholder="Email"
          value={form.email}
          onChange={handleChange}
          required
        />
        <br />
        <input
          type="password"
          name="password"
          placeholder="Password"
          value={form.password}
          onChange={handleChange}
          required
        />
        <br />
        <input
          type="text"
          name="first_name"
          placeholder="first name"
          value={form.first_name}
          onChange={handleChange}
          required
        />
        <br />
        <input
          type="text"
          name="last_name"
          placeholder="last name"
          value={form.last_name}
          onChange={handleChange}
          required
        />
        <br />
        <button type="submit">Register</button>
      </form>
      <p>{message}</p>
    </div>
  );
}

export default Register;