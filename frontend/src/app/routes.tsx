import { Navigate, createBrowserRouter } from "react-router-dom";
import { CitizenLayout } from "@/layouts/CitizenLayout";
import { MunicipalLayout } from "@/layouts/MunicipalLayout";
import { SettingsAdminPage } from "@/modules/admin/SettingsAdminPage";
import { AnalyticsPage } from "@/modules/analytics/AnalyticsPage";
import { LoginPage } from "@/modules/auth/LoginPage";
import { ProtectedRoute } from "@/modules/auth/ProtectedRoute";
import { RegisterPage } from "@/modules/auth/RegisterPage";
import { CityMapPage } from "@/modules/city-map/CityMapPage";
import { CitizenComplaintsPage } from "@/modules/complaints/CitizenComplaintsPage";
import { CitizenDashboardPage } from "@/modules/complaints/CitizenDashboardPage";
import { CitizenHomePage } from "@/modules/complaints/CitizenHomePage";
import { CitizenProfilePage } from "@/modules/complaints/CitizenProfilePage";
import { ComplaintDetailPage } from "@/modules/complaints/ComplaintDetailPage";
import { MunicipalComplaintsPage } from "@/modules/complaints/MunicipalComplaintsPage";
import { SubmitComplaintPage } from "@/modules/complaints/SubmitComplaintPage";
import { OverviewDashboardPage } from "@/modules/dashboard/OverviewDashboardPage";
import { DepartmentsPage } from "@/modules/departments/DepartmentsPage";
import { FieldOperationsPage } from "@/modules/field-operations/FieldOperationsPage";
import { NotificationsPage } from "@/modules/notifications/NotificationsPage";
import { ReportsPage } from "@/modules/reports/ReportsPage";
import { RoadInfrastructurePage } from "@/modules/roads/RoadInfrastructurePage";
import { WasteManagementPage } from "@/modules/waste/WasteManagementPage";
import { WaterManagementPage } from "@/modules/water/WaterManagementPage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <CitizenLayout />,
    children: [
      { index: true, element: <CitizenHomePage /> },
      {
        path: "portal/dashboard",
        element: (
          <ProtectedRoute>
            <CitizenDashboardPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "portal/complaints",
        element: (
          <ProtectedRoute>
            <CitizenComplaintsPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "portal/complaints/new",
        element: (
          <ProtectedRoute>
            <SubmitComplaintPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "portal/complaints/:id",
        element: (
          <ProtectedRoute>
            <ComplaintDetailPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "portal/profile",
        element: (
          <ProtectedRoute>
            <CitizenProfilePage />
          </ProtectedRoute>
        ),
      },
    ],
  },
  { path: "/login", element: <LoginPage /> },
  { path: "/register", element: <RegisterPage /> },
  {
    path: "/app",
    element: (
      <ProtectedRoute
        allowedRoles={[
          "field_officer",
          "department_supervisor",
          "department_admin",
          "city_admin",
        ]}
      >
        <MunicipalLayout />
      </ProtectedRoute>
    ),
    children: [
      { index: true, element: <Navigate to="/app/overview" replace /> },
      { path: "overview", element: <OverviewDashboardPage /> },
      { path: "map", element: <CityMapPage /> },
      { path: "complaints", element: <MunicipalComplaintsPage /> },
      { path: "waste", element: <WasteManagementPage /> },
      { path: "water", element: <WaterManagementPage /> },
      { path: "roads", element: <RoadInfrastructurePage /> },
      { path: "departments", element: <DepartmentsPage /> },
      { path: "field-operations", element: <FieldOperationsPage /> },
      { path: "analytics", element: <AnalyticsPage /> },
      { path: "reports", element: <ReportsPage /> },
      { path: "notifications", element: <NotificationsPage /> },
      { path: "settings", element: <SettingsAdminPage /> },
    ],
  },
]);
