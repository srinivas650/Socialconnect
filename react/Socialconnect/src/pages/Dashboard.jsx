import React, { useEffect, useState } from "react";
import { getProfile } from "../api";

function Dashboard() {
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchProfile = async () => {
      const token = localStorage.getItem("access");
      if (!token) {
        setError("⚠ Please login first.");
        return;
      }
      const data = await getProfile(token);
      if (data.id) {
        setProfile(data);
      } else {
        setError("❌ " + (data.detail || "Failed to fetch profile"));
      }
    };
    fetchProfile();
  }, []);

  return (
    <div>
      <h2>Dashboard (Profile)</h2>
      {error && <p>{error}</p>}
      {profile ? (
        <div>
          <p><b>ID:</b> {profile.id}</p>
          <p><b>Username:</b> {profile.username}</p>
          <p><b>Email:</b> {profile.email}</p>
          <p><b>First Name:</b> {profile.first_name}</p>
          <p><b>Last Name:</b> {profile.last_name}</p>
        </div>
      ) : (
        !error && <p>Loading...</p>
      )}
    </div>
  );
}

export default Dashboard;