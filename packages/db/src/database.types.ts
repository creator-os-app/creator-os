export type Json = string | number | boolean | null | { [key: string]: Json | undefined } | Json[];

export type Database = {
  public: {
    Tables: {
      audit_log: {
        Row: {
          action: string;
          actor_kind: string;
          actor_user_id: string | null;
          after: Json | null;
          before: Json | null;
          entity_id: string | null;
          entity_type: string;
          id: number;
          metadata: NonNullable<Json>;
          occurred_at: string;
          org_id: string | null;
        };
        ComputedFields: never;
        Insert: {
          action: string;
          actor_kind: string;
          actor_user_id?: string | null;
          after?: Json | null;
          before?: Json | null;
          entity_id?: string | null;
          entity_type: string;
          id?: never;
          metadata?: NonNullable<Json>;
          occurred_at?: string;
          org_id?: string | null;
        };
        Update: {
          action?: string;
          actor_kind?: string;
          actor_user_id?: string | null;
          after?: Json | null;
          before?: Json | null;
          entity_id?: string | null;
          entity_type?: string;
          id?: never;
          metadata?: NonNullable<Json>;
          occurred_at?: string;
          org_id?: string | null;
        };
        Relationships: [];
      };
      brand_profiles: {
        Row: {
          created_at: string;
          description: string | null;
          industry: string | null;
          org_id: string;
          org_kind: Database["public"]["Enums"]["org_kind"];
          updated_at: string;
          website: string | null;
        };
        ComputedFields: never;
        Insert: {
          created_at?: string;
          description?: string | null;
          industry?: string | null;
          org_id: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          updated_at?: string;
          website?: string | null;
        };
        Update: {
          created_at?: string;
          description?: string | null;
          industry?: string | null;
          org_id?: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          updated_at?: string;
          website?: string | null;
        };
        Relationships: [
          {
            foreignKeyName: "brand_profiles_org_id_org_kind_fkey";
            columns: ["org_id", "org_kind"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id", "kind"];
          },
        ];
      };
      creator_profiles: {
        Row: {
          bio: string | null;
          country: string | null;
          created_at: string;
          headline: string | null;
          languages: string[];
          niches: string[];
          org_id: string;
          org_kind: Database["public"]["Enums"]["org_kind"];
          updated_at: string;
          visibility: string;
        };
        ComputedFields: never;
        Insert: {
          bio?: string | null;
          country?: string | null;
          created_at?: string;
          headline?: string | null;
          languages?: string[];
          niches?: string[];
          org_id: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          updated_at?: string;
          visibility?: string;
        };
        Update: {
          bio?: string | null;
          country?: string | null;
          created_at?: string;
          headline?: string | null;
          languages?: string[];
          niches?: string[];
          org_id?: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          updated_at?: string;
          visibility?: string;
        };
        Relationships: [
          {
            foreignKeyName: "creator_profiles_org_id_org_kind_fkey";
            columns: ["org_id", "org_kind"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id", "kind"];
          },
        ];
      };
      creator_social_accounts: {
        Row: {
          created_at: string;
          follower_count: number | null;
          handle: string;
          id: string;
          network: Database["public"]["Enums"]["social_network"];
          org_id: string;
          org_kind: Database["public"]["Enums"]["org_kind"];
          updated_at: string;
          url: string | null;
          verified_at: string | null;
        };
        ComputedFields: never;
        Insert: {
          created_at?: string;
          follower_count?: number | null;
          handle: string;
          id?: string;
          network: Database["public"]["Enums"]["social_network"];
          org_id: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          updated_at?: string;
          url?: string | null;
          verified_at?: string | null;
        };
        Update: {
          created_at?: string;
          follower_count?: number | null;
          handle?: string;
          id?: string;
          network?: Database["public"]["Enums"]["social_network"];
          org_id?: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          updated_at?: string;
          url?: string | null;
          verified_at?: string | null;
        };
        Relationships: [
          {
            foreignKeyName: "creator_social_accounts_org_id_org_kind_fkey";
            columns: ["org_id", "org_kind"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id", "kind"];
          },
        ];
      };
      external_earnings: {
        Row: {
          amount_cents: number;
          brand_name: string | null;
          created_at: string;
          created_by: string | null;
          currency: string;
          deleted_at: string | null;
          expected_pay_date: string | null;
          id: string;
          notes: string | null;
          opportunity_id: string | null;
          org_id: string;
          org_kind: Database["public"]["Enums"]["org_kind"];
          platform_id: string | null;
          received_at: string | null;
          state: Database["public"]["Enums"]["earning_state"];
          updated_at: string;
        };
        ComputedFields: never;
        Insert: {
          amount_cents: number;
          brand_name?: string | null;
          created_at?: string;
          created_by?: string | null;
          currency?: string;
          deleted_at?: string | null;
          expected_pay_date?: string | null;
          id?: string;
          notes?: string | null;
          opportunity_id?: string | null;
          org_id: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          platform_id?: string | null;
          received_at?: string | null;
          state?: Database["public"]["Enums"]["earning_state"];
          updated_at?: string;
        };
        Update: {
          amount_cents?: number;
          brand_name?: string | null;
          created_at?: string;
          created_by?: string | null;
          currency?: string;
          deleted_at?: string | null;
          expected_pay_date?: string | null;
          id?: string;
          notes?: string | null;
          opportunity_id?: string | null;
          org_id?: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          platform_id?: string | null;
          received_at?: string | null;
          state?: Database["public"]["Enums"]["earning_state"];
          updated_at?: string;
        };
        Relationships: [
          {
            foreignKeyName: "external_earnings_opportunity_id_org_id_fkey";
            columns: ["opportunity_id", "org_id"];
            isOneToOne: false;
            referencedRelation: "opportunities";
            referencedColumns: ["id", "org_id"];
          },
          {
            foreignKeyName: "external_earnings_org_id_org_kind_fkey";
            columns: ["org_id", "org_kind"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id", "kind"];
          },
          {
            foreignKeyName: "external_earnings_platform_id_fkey";
            columns: ["platform_id"];
            isOneToOne: false;
            referencedRelation: "platforms";
            referencedColumns: ["id"];
          },
        ];
      };
      feature_flags: {
        Row: {
          created_at: string;
          description: string | null;
          enabled: boolean;
          key: string;
          updated_at: string;
          value: NonNullable<Json>;
        };
        ComputedFields: never;
        Insert: {
          created_at?: string;
          description?: string | null;
          enabled?: boolean;
          key: string;
          updated_at?: string;
          value?: NonNullable<Json>;
        };
        Update: {
          created_at?: string;
          description?: string | null;
          enabled?: boolean;
          key?: string;
          updated_at?: string;
          value?: NonNullable<Json>;
        };
        Relationships: [];
      };
      notifications: {
        Row: {
          body: string | null;
          created_at: string;
          id: string;
          kind: string;
          org_id: string | null;
          payload: NonNullable<Json>;
          read_at: string | null;
          scheduled_for: string | null;
          sent_at: string | null;
          title: string;
          user_id: string;
        };
        ComputedFields: never;
        Insert: {
          body?: string | null;
          created_at?: string;
          id?: string;
          kind: string;
          org_id?: string | null;
          payload?: NonNullable<Json>;
          read_at?: string | null;
          scheduled_for?: string | null;
          sent_at?: string | null;
          title: string;
          user_id: string;
        };
        Update: {
          body?: string | null;
          created_at?: string;
          id?: string;
          kind?: string;
          org_id?: string | null;
          payload?: NonNullable<Json>;
          read_at?: string | null;
          scheduled_for?: string | null;
          sent_at?: string | null;
          title?: string;
          user_id?: string;
        };
        Relationships: [
          {
            foreignKeyName: "notifications_org_id_fkey";
            columns: ["org_id"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id"];
          },
        ];
      };
      opportunities: {
        Row: {
          brand_name: string;
          brief: string | null;
          connection_id: string | null;
          created_at: string;
          created_by: string | null;
          currency: string;
          deleted_at: string | null;
          due_at: string | null;
          external_id: string | null;
          id: string;
          last_synced_at: string | null;
          notes: string | null;
          offered_cents: number | null;
          org_id: string;
          org_kind: Database["public"]["Enums"]["org_kind"];
          platform_id: string | null;
          raw: NonNullable<Json>;
          source: Database["public"]["Enums"]["opportunity_source"];
          stage: Database["public"]["Enums"]["opportunity_stage"];
          sync_state: Database["public"]["Enums"]["sync_status"];
          title: string;
          updated_at: string;
          url: string | null;
        };
        ComputedFields: never;
        Insert: {
          brand_name: string;
          brief?: string | null;
          connection_id?: string | null;
          created_at?: string;
          created_by?: string | null;
          currency?: string;
          deleted_at?: string | null;
          due_at?: string | null;
          external_id?: string | null;
          id?: string;
          last_synced_at?: string | null;
          notes?: string | null;
          offered_cents?: number | null;
          org_id: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          platform_id?: string | null;
          raw?: NonNullable<Json>;
          source?: Database["public"]["Enums"]["opportunity_source"];
          stage?: Database["public"]["Enums"]["opportunity_stage"];
          sync_state?: Database["public"]["Enums"]["sync_status"];
          title: string;
          updated_at?: string;
          url?: string | null;
        };
        Update: {
          brand_name?: string;
          brief?: string | null;
          connection_id?: string | null;
          created_at?: string;
          created_by?: string | null;
          currency?: string;
          deleted_at?: string | null;
          due_at?: string | null;
          external_id?: string | null;
          id?: string;
          last_synced_at?: string | null;
          notes?: string | null;
          offered_cents?: number | null;
          org_id?: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          platform_id?: string | null;
          raw?: NonNullable<Json>;
          source?: Database["public"]["Enums"]["opportunity_source"];
          stage?: Database["public"]["Enums"]["opportunity_stage"];
          sync_state?: Database["public"]["Enums"]["sync_status"];
          title?: string;
          updated_at?: string;
          url?: string | null;
        };
        Relationships: [
          {
            foreignKeyName: "opportunities_connection_id_org_id_fkey";
            columns: ["connection_id", "org_id"];
            isOneToOne: false;
            referencedRelation: "platform_connections";
            referencedColumns: ["id", "org_id"];
          },
          {
            foreignKeyName: "opportunities_org_id_org_kind_fkey";
            columns: ["org_id", "org_kind"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id", "kind"];
          },
          {
            foreignKeyName: "opportunities_platform_id_fkey";
            columns: ["platform_id"];
            isOneToOne: false;
            referencedRelation: "platforms";
            referencedColumns: ["id"];
          },
        ];
      };
      org_invitations: {
        Row: {
          accepted_at: string | null;
          accepted_by: string | null;
          created_at: string;
          email: string;
          expires_at: string;
          id: string;
          invited_by: string | null;
          org_id: string;
          revoked_at: string | null;
          role: Database["public"]["Enums"]["org_role"];
          token_hash: string;
          updated_at: string;
        };
        ComputedFields: never;
        Insert: {
          accepted_at?: string | null;
          accepted_by?: string | null;
          created_at?: string;
          email: string;
          expires_at?: string;
          id?: string;
          invited_by?: string | null;
          org_id: string;
          revoked_at?: string | null;
          role: Database["public"]["Enums"]["org_role"];
          token_hash: string;
          updated_at?: string;
        };
        Update: {
          accepted_at?: string | null;
          accepted_by?: string | null;
          created_at?: string;
          email?: string;
          expires_at?: string;
          id?: string;
          invited_by?: string | null;
          org_id?: string;
          revoked_at?: string | null;
          role?: Database["public"]["Enums"]["org_role"];
          token_hash?: string;
          updated_at?: string;
        };
        Relationships: [
          {
            foreignKeyName: "org_invitations_org_id_fkey";
            columns: ["org_id"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id"];
          },
        ];
      };
      org_members: {
        Row: {
          created_at: string;
          org_id: string;
          role: Database["public"]["Enums"]["org_role"];
          updated_at: string;
          user_id: string;
        };
        ComputedFields: never;
        Insert: {
          created_at?: string;
          org_id: string;
          role: Database["public"]["Enums"]["org_role"];
          updated_at?: string;
          user_id: string;
        };
        Update: {
          created_at?: string;
          org_id?: string;
          role?: Database["public"]["Enums"]["org_role"];
          updated_at?: string;
          user_id?: string;
        };
        Relationships: [
          {
            foreignKeyName: "org_members_org_id_fkey";
            columns: ["org_id"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id"];
          },
        ];
      };
      organizations: {
        Row: {
          created_at: string;
          created_by: string | null;
          deleted_at: string | null;
          id: string;
          is_personal: boolean;
          kind: Database["public"]["Enums"]["org_kind"];
          name: string;
          slug: string;
          updated_at: string;
          verified_at: string | null;
        };
        ComputedFields: never;
        Insert: {
          created_at?: string;
          created_by?: string | null;
          deleted_at?: string | null;
          id?: string;
          is_personal?: boolean;
          kind: Database["public"]["Enums"]["org_kind"];
          name: string;
          slug: string;
          updated_at?: string;
          verified_at?: string | null;
        };
        Update: {
          created_at?: string;
          created_by?: string | null;
          deleted_at?: string | null;
          id?: string;
          is_personal?: boolean;
          kind?: Database["public"]["Enums"]["org_kind"];
          name?: string;
          slug?: string;
          updated_at?: string;
          verified_at?: string | null;
        };
        Relationships: [];
      };
      platform_connections: {
        Row: {
          created_at: string;
          credentials_ref: string | null;
          external_account_id: string | null;
          external_handle: string | null;
          id: string;
          last_sync_at: string | null;
          last_sync_error: string | null;
          last_sync_status: Database["public"]["Enums"]["sync_status"];
          org_id: string;
          org_kind: Database["public"]["Enums"]["org_kind"];
          platform_id: string;
          status: Database["public"]["Enums"]["connection_status"];
          updated_at: string;
        };
        ComputedFields: never;
        Insert: {
          created_at?: string;
          credentials_ref?: string | null;
          external_account_id?: string | null;
          external_handle?: string | null;
          id?: string;
          last_sync_at?: string | null;
          last_sync_error?: string | null;
          last_sync_status?: Database["public"]["Enums"]["sync_status"];
          org_id: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          platform_id: string;
          status?: Database["public"]["Enums"]["connection_status"];
          updated_at?: string;
        };
        Update: {
          created_at?: string;
          credentials_ref?: string | null;
          external_account_id?: string | null;
          external_handle?: string | null;
          id?: string;
          last_sync_at?: string | null;
          last_sync_error?: string | null;
          last_sync_status?: Database["public"]["Enums"]["sync_status"];
          org_id?: string;
          org_kind?: Database["public"]["Enums"]["org_kind"];
          platform_id?: string;
          status?: Database["public"]["Enums"]["connection_status"];
          updated_at?: string;
        };
        Relationships: [
          {
            foreignKeyName: "platform_connections_org_id_org_kind_fkey";
            columns: ["org_id", "org_kind"];
            isOneToOne: false;
            referencedRelation: "organizations";
            referencedColumns: ["id", "kind"];
          },
          {
            foreignKeyName: "platform_connections_platform_id_fkey";
            columns: ["platform_id"];
            isOneToOne: false;
            referencedRelation: "platforms";
            referencedColumns: ["id"];
          },
        ];
      };
      platforms: {
        Row: {
          capabilities: NonNullable<Json>;
          created_at: string;
          id: string;
          is_active: boolean;
          kind: Database["public"]["Enums"]["platform_kind"];
          name: string;
          slug: string;
          updated_at: string;
          website_url: string | null;
        };
        ComputedFields: never;
        Insert: {
          capabilities?: NonNullable<Json>;
          created_at?: string;
          id?: string;
          is_active?: boolean;
          kind?: Database["public"]["Enums"]["platform_kind"];
          name: string;
          slug: string;
          updated_at?: string;
          website_url?: string | null;
        };
        Update: {
          capabilities?: NonNullable<Json>;
          created_at?: string;
          id?: string;
          is_active?: boolean;
          kind?: Database["public"]["Enums"]["platform_kind"];
          name?: string;
          slug?: string;
          updated_at?: string;
          website_url?: string | null;
        };
        Relationships: [];
      };
      profiles: {
        Row: {
          avatar_url: string | null;
          created_at: string;
          display_name: string | null;
          id: string;
          locale: string;
          onboarding_completed_at: string | null;
          timezone: string;
          updated_at: string;
        };
        ComputedFields: never;
        Insert: {
          avatar_url?: string | null;
          created_at?: string;
          display_name?: string | null;
          id: string;
          locale?: string;
          onboarding_completed_at?: string | null;
          timezone?: string;
          updated_at?: string;
        };
        Update: {
          avatar_url?: string | null;
          created_at?: string;
          display_name?: string | null;
          id?: string;
          locale?: string;
          onboarding_completed_at?: string | null;
          timezone?: string;
          updated_at?: string;
        };
        Relationships: [];
      };
      staff_members: {
        Row: {
          created_at: string;
          granted_at: string;
          granted_by: string | null;
          revoked_at: string | null;
          role: Database["public"]["Enums"]["staff_role"];
          updated_at: string;
          user_id: string;
        };
        ComputedFields: never;
        Insert: {
          created_at?: string;
          granted_at?: string;
          granted_by?: string | null;
          revoked_at?: string | null;
          role: Database["public"]["Enums"]["staff_role"];
          updated_at?: string;
          user_id: string;
        };
        Update: {
          created_at?: string;
          granted_at?: string;
          granted_by?: string | null;
          revoked_at?: string | null;
          role?: Database["public"]["Enums"]["staff_role"];
          updated_at?: string;
          user_id?: string;
        };
        Relationships: [];
      };
      sync_runs: {
        Row: {
          connection_id: string;
          counts: NonNullable<Json>;
          error: string | null;
          finished_at: string | null;
          id: string;
          org_id: string;
          started_at: string;
          status: Database["public"]["Enums"]["sync_status"];
        };
        ComputedFields: never;
        Insert: {
          connection_id: string;
          counts?: NonNullable<Json>;
          error?: string | null;
          finished_at?: string | null;
          id?: string;
          org_id: string;
          started_at?: string;
          status?: Database["public"]["Enums"]["sync_status"];
        };
        Update: {
          connection_id?: string;
          counts?: NonNullable<Json>;
          error?: string | null;
          finished_at?: string | null;
          id?: string;
          org_id?: string;
          started_at?: string;
          status?: Database["public"]["Enums"]["sync_status"];
        };
        Relationships: [
          {
            foreignKeyName: "sync_runs_connection_id_org_id_fkey";
            columns: ["connection_id", "org_id"];
            isOneToOne: false;
            referencedRelation: "platform_connections";
            referencedColumns: ["id", "org_id"];
          },
        ];
      };
    };
    Views: {
      [_ in never]: never;
    };
    Functions: {
      accept_org_invitation: { Args: { p_token: string }; Returns: string };
      create_org_invitation: {
        Args: {
          p_email: string;
          p_org_id: string;
          p_role: Database["public"]["Enums"]["org_role"];
        };
        Returns: string;
      };
      create_organization: {
        Args: { p_kind: Database["public"]["Enums"]["org_kind"]; p_name: string };
        Returns: string;
      };
      remove_org_member: { Args: { p_org_id: string; p_user_id: string }; Returns: undefined };
      revoke_org_invitation: { Args: { p_invitation_id: string }; Returns: undefined };
      set_org_member_role: {
        Args: {
          p_org_id: string;
          p_role: Database["public"]["Enums"]["org_role"];
          p_user_id: string;
        };
        Returns: undefined;
      };
    };
    Enums: {
      connection_status: "pending" | "connected" | "error" | "revoked";
      earning_state: "potential" | "earned" | "receivable" | "received" | "disputed";
      opportunity_source: "native" | "platform" | "email" | "manual" | "csv";
      opportunity_stage:
        | "lead"
        | "applied"
        | "negotiating"
        | "won"
        | "in_production"
        | "delivered"
        | "paid"
        | "lost";
      org_kind: "creator" | "brand" | "agency" | "internal";
      org_role: "viewer" | "member" | "admin" | "owner";
      platform_kind: "marketplace" | "social" | "email" | "payments" | "manual" | "other";
      social_network: "tiktok" | "instagram" | "youtube" | "x" | "facebook" | "other";
      staff_role: "support" | "ops" | "founder";
      sync_status: "never" | "in_progress" | "ok" | "error";
    };
    CompositeTypes: {
      [_ in never]: never;
    };
  };
};

type DatabaseWithoutInternals = Omit<Database, "__InternalSupabase">;

type DefaultSchema = DatabaseWithoutInternals[Extract<keyof Database, "public">];

export type Tables<
  DefaultSchemaTableNameOrOptions extends
    | keyof (DefaultSchema["Tables"] & DefaultSchema["Views"])
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends (DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"] &
        DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Views"])
    : never) = never,
> = DefaultSchemaTableNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"] &
      DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Views"])[TableName] extends {
      Row: infer R;
    }
    ? R
    : never
  : DefaultSchemaTableNameOrOptions extends keyof (DefaultSchema["Tables"] & DefaultSchema["Views"])
    ? (DefaultSchema["Tables"] & DefaultSchema["Views"])[DefaultSchemaTableNameOrOptions] extends {
        Row: infer R;
      }
      ? R
      : never
    : never;

export type TablesInsert<
  DefaultSchemaTableNameOrOptions extends
    keyof DefaultSchema["Tables"] | { schema: keyof DatabaseWithoutInternals },
  TableName extends (DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"]
    : never) = never,
> = DefaultSchemaTableNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"][TableName] extends {
      Insert: infer I;
    }
    ? I
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema["Tables"]
    ? DefaultSchema["Tables"][DefaultSchemaTableNameOrOptions] extends {
        Insert: infer I;
      }
      ? I
      : never
    : never;

export type TablesUpdate<
  DefaultSchemaTableNameOrOptions extends
    keyof DefaultSchema["Tables"] | { schema: keyof DatabaseWithoutInternals },
  TableName extends (DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"]
    : never) = never,
> = DefaultSchemaTableNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"][TableName] extends {
      Update: infer U;
    }
    ? U
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema["Tables"]
    ? DefaultSchema["Tables"][DefaultSchemaTableNameOrOptions] extends {
        Update: infer U;
      }
      ? U
      : never
    : never;

export type Enums<
  DefaultSchemaEnumNameOrOptions extends
    keyof DefaultSchema["Enums"] | { schema: keyof DatabaseWithoutInternals },
  EnumName extends (DefaultSchemaEnumNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions["schema"]]["Enums"]
    : never) = never,
> = DefaultSchemaEnumNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions["schema"]]["Enums"][EnumName]
  : DefaultSchemaEnumNameOrOptions extends keyof DefaultSchema["Enums"]
    ? DefaultSchema["Enums"][DefaultSchemaEnumNameOrOptions]
    : never;

export type CompositeTypes<
  PublicCompositeTypeNameOrOptions extends
    keyof DefaultSchema["CompositeTypes"] | { schema: keyof DatabaseWithoutInternals },
  CompositeTypeName extends (PublicCompositeTypeNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions["schema"]]["CompositeTypes"]
    : never) = never,
> = PublicCompositeTypeNameOrOptions extends { schema: keyof DatabaseWithoutInternals }
  ? DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions["schema"]]["CompositeTypes"][CompositeTypeName]
  : PublicCompositeTypeNameOrOptions extends keyof DefaultSchema["CompositeTypes"]
    ? DefaultSchema["CompositeTypes"][PublicCompositeTypeNameOrOptions]
    : never;

export const Constants = {
  public: {
    Enums: {
      connection_status: ["pending", "connected", "error", "revoked"],
      earning_state: ["potential", "earned", "receivable", "received", "disputed"],
      opportunity_source: ["native", "platform", "email", "manual", "csv"],
      opportunity_stage: [
        "lead",
        "applied",
        "negotiating",
        "won",
        "in_production",
        "delivered",
        "paid",
        "lost",
      ],
      org_kind: ["creator", "brand", "agency", "internal"],
      org_role: ["viewer", "member", "admin", "owner"],
      platform_kind: ["marketplace", "social", "email", "payments", "manual", "other"],
      social_network: ["tiktok", "instagram", "youtube", "x", "facebook", "other"],
      staff_role: ["support", "ops", "founder"],
      sync_status: ["never", "in_progress", "ok", "error"],
    },
  },
} as const;
