// Orders the Configuration sidebar by topic rather than by where each page sits
// in the SIS menu. Each key is a subfolder holding related pages; the order of
// pages inside a folder is set by that folder's own `_meta.ts`.
export default {
  index: 'Overview',
  students: 'Students',
  employees: 'Employees',
  'user-management': 'User Management',
  'user-activity': 'User Activity'
}
